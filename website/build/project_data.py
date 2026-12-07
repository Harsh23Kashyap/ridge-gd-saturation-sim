"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def slope(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def seeds_from_cells(cells, ns, rs):
    """Per seed and r: the five tuned cells and the slope of log(ridge risk / GD risk) on log n."""
    by = {}
    for c in cells:
        by.setdefault(c["seed"], {}).setdefault(str(c["r"]), {})[c["n"]] = c
    out = []
    for seed in sorted(by):
        entry = {"seed": seed, "settings": {}}
        for r in rs:
            rows = [by[seed][str(r)][n] for n in ns]
            s = slope([math.log(n) for n in ns], [math.log(c["ridge_risk"] / c["gd_risk"]) for c in rows])
            entry["settings"][str(r)] = {
                "ratio_slope": s,
                "rows": [{"n": c["n"], "ridge_risk": c["ridge_risk"], "gd_risk": c["gd_risk"], "ridge_reg": c["ridge_reg"], "gd_tau": c["gd_tau"]} for c in rows],
            }
        entry["d"] = entry["settings"][str(rs[1])]["ratio_slope"] - entry["settings"][str(rs[0])]["ratio_slope"]
        out.append(entry)
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    ev = json.load(open(os.path.join(PKG, "results", "evaluation.json")))
    summary = json.load(open(os.path.join(PKG, "results", "evaluation-summary.json")))
    seeds = seeds_from_cells(ev["cells"], ev["ns"], ev["rs"])
    mean_d = sum(s["d"] for s in seeds) / len(seeds)
    assert abs(mean_d - summary["paired_difference"]["mean"]) < 1e-9, "per-seed D does not reproduce the summary mean"
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "instance": {"a": ev["a"], "d": ev["d"], "ns": ev["ns"], "rs": ev["rs"]},
        "paired_difference": {"mean": summary["paired_difference"]["mean"], "ci95": summary["paired_difference"]["ci95"],
                              "target": summary["per_r"]["2.0"]["ratio_slope_predicted"] - summary["per_r"]["0.5"]["ratio_slope_predicted"]},
        "seeds": seeds,
        "source": {"cells": "results/evaluation.json", "cells_sha256": sha256(os.path.join(PKG, "results", "evaluation.json"))},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
