"""Independent validator for results/evaluation.json.

Built from PROTOCOL.md only; imports nothing from src/ or scripts/.
Usage: python3 validate/validate_evaluation.py <grid.json> <summary.json> <out.json>
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SEEDS = list(range(1000, 1020))
NS = [128, 256, 512, 1024, 2048]
RS = [0.5, 2.0]
GRID = np.logspace(-7, 2, 91)
T19 = 2.093
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def slope(ns, ys):
    x = np.log(np.asarray(ns, float))
    y = np.log(np.asarray(ys, float))
    x = x - x.mean()
    return float((x * (y - y.mean())).sum() / (x * x).sum())


def grid_index(v):
    i = int(np.argmin(np.abs(np.log(GRID) - math.log(v))))
    return i if abs(math.log(GRID[i]) - math.log(v)) < 1e-9 else None


def recompute(rec):
    """Recompute every reported quantity from raw cells; returns (checks, recomputed)."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    cells = rec["cells"]
    check("header matches protocol", rec["a"] == 2.0 and rec["d"] == 2000 and rec["rs"] == RS and rec["ns"] == NS
          and rec["seeds"] == [1000, 1019] and rec["grid"][2] == 91, f"a={rec['a']} d={rec['d']} seeds={rec['seeds']}")
    keys = [(c["r"], c["n"], c["seed"]) for c in cells]
    want = [(r, n, s) for r in RS for n in NS for s in SEEDS]
    check("cell count 200", len(cells) == 200, f"{len(cells)} of 200")
    check("cohort split: only evaluation seeds 1000 to 1019, each (r, n, seed) once", sorted(keys) == sorted(want),
          f"{len(set(keys))} distinct keys; dev seeds present: {sum(1 for k in keys if k[2] < 1000)}")
    check("cell order is r, n, seed as run", keys == want, "order matches runner loop" if keys == want else "order differs")
    check("constant a and d per cell", all(c["a"] == 2.0 and c["d"] == 2000 for c in cells))
    bad_grid, bad_edge, bad_bias = 0, 0, 0
    edges = 0
    for c in cells:
        ir, ig = grid_index(c["ridge_reg"]), grid_index(1.0 / c["gd_tau"])
        if ir is None or ig is None:
            bad_grid += 1
            continue
        if c["ridge_edge"] != (ir in (0, 90)) or c["gd_edge"] != (ig in (0, 90)):
            bad_edge += 1
        edges += int(c["ridge_edge"] or c["gd_edge"])
        if not (0 <= c["ridge_bias"] <= c["ridge_risk"] and 0 <= c["gd_bias"] <= c["gd_risk"]):
            bad_bias += 1
    check("tuned levels lie on the 91-point grid", bad_grid == 0, f"{bad_grid} of 200 off grid")
    check("edge flags agree with grid index", bad_edge == 0, f"{bad_edge} of 200 disagree")
    check("identity 0 <= bias <= risk for both estimators", bad_bias == 0, f"{bad_bias} of 200 violate")

    by = {(c["r"], c["n"], c["seed"]): c for c in cells}
    out = {"per_r": {}, "grid_edge_cells_total": edges}
    ratio = {}
    for r in RS:
        ratio[r] = [slope(NS, [by[(r, n, s)]["ridge_risk"] / by[(r, n, s)]["gd_risk"] for n in NS]) for s in SEEDS]
        mr = [np.mean([by[(r, n, s)]["ridge_risk"] for s in SEEDS]) for n in NS]
        mg = [np.mean([by[(r, n, s)]["gd_risk"] for s in SEEDS]) for n in NS]
        out["per_r"][str(r)] = {
            "fitted_exponent": {"ridge": -slope(NS, mr), "gd": -slope(NS, mg)},
            "gd_below_ridge_cells": [sum(by[(r, n, s)]["gd_risk"] < by[(r, n, s)]["ridge_risk"] for n in NS for s in SEEDS), 100],
            "grid_edge_cells": sum(int(by[(r, n, s)]["ridge_edge"] or by[(r, n, s)]["gd_edge"]) for n in NS for s in SEEDS),
            "tuning_slope": {
                "ridge_reg": slope(NS, [math.exp(np.mean([math.log(by[(r, n, s)]["ridge_reg"]) for s in SEEDS])) for n in NS]),
                "gd_inverse_tau": slope(NS, [math.exp(np.mean([-math.log(by[(r, n, s)]["gd_tau"]) for s in SEEDS])) for n in NS]),
            },
            "ratio_slope_mean": float(np.mean(ratio[r])),
            "ratio_slope_sd": float(np.std(ratio[r], ddof=1)),
            "mean_risk": {"ridge": [float(v) for v in mr], "gd": [float(v) for v in mg]},
        }
    diff = np.array(ratio[2.0]) - np.array(ratio[0.5])
    m, sd = float(diff.mean()), float(diff.std(ddof=1))
    hw = T19 * sd / math.sqrt(len(diff))
    out["paired_difference"] = {"mean": m, "sd": sd, "ci95": [m - hw, m + hw], "half_width": hw,
                                "positive_seeds": [int((diff > 0).sum()), len(diff)]}
    pos = int((diff > 0).sum())
    a = (m - hw) > 0 and pos >= 15
    b = (m - hw) >= -0.03 and (m + hw) <= 0.03
    out["outcome"] = "A" if a else ("B" if b else "inconclusive")
    t2, t05 = out["per_r"]["2.0"]["tuning_slope"], out["per_r"]["0.5"]["tuning_slope"]
    out["mechanism_pass"] = (t2["gd_inverse_tau"] - t2["ridge_reg"] >= 0.10) and abs(t05["gd_inverse_tau"] - t05["ridge_reg"]) <= 0.10
    return checks, out


def close(a, b):
    if isinstance(a, dict):
        return all(close(a[k], b.get(k)) for k in a if k in b) and all(k in b for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))
    return a == b


def compare_summary(re, summ):
    """Compare recomputed values with the producer summary; returns list of mismatching paths."""
    bad = []
    for r in ("0.5", "2.0"):
        for k, v in re["per_r"][r].items():
            if not close(v, summ["per_r"][r].get(k)):
                bad.append(f"per_r.{r}.{k}")
    for k, v in re["paired_difference"].items():
        if not close(v, summ["paired_difference"].get(k)):
            bad.append(f"paired_difference.{k}")
    return bad


def validate(rec, summ, expected_hash=None, actual_hash=None):
    checks, re = recompute(rec)
    if expected_hash is not None:
        checks.append({"name": "input sha256 equals hash recorded in summary", "ok": expected_hash == actual_hash,
                       "detail": f"recorded {expected_hash[:12]}, actual {actual_hash[:12]}"})
    bad = compare_summary(re, summ)
    checks.append({"name": "every reported summary value recomputed within 1e-9", "ok": not bad,
                   "detail": "mismatch: " + ", ".join(bad) if bad else "all per_r and paired_difference fields match"})
    return all(c["ok"] for c in checks), checks, re


def corruptions(rec, summ):
    tests = []

    def run(name, mutate):
        r2 = copy.deepcopy(rec)
        mutate(r2)
        try:
            ok, _, _ = validate(r2, summ)
        except Exception as e:  # a crash on corrupted input also counts as rejection
            ok = False
        tests.append({"name": name, "rejected": not ok})

    def reorder(r):
        r["cells"][0], r["cells"][1] = r["cells"][1], r["cells"][0]

    def score(r):
        c = next(c for c in r["cells"] if c["r"] == 2.0 and c["n"] == 2048 and c["seed"] == 1007)
        c["ridge_risk"] *= 1.05

    def membership(r):
        c = next(c for c in r["cells"] if c["r"] == 2.0 and c["n"] == 512 and c["seed"] == 1003)
        c["seed"] = 3

    def drop(r):
        r["cells"].pop(57)

    def label(r):
        c = next(c for c in r["cells"] if c["r"] == 0.5 and c["n"] == 1024 and c["seed"] == 1011)
        c["r"] = 2.0

    def swap_estimators(r):
        c = r["cells"][120]
        c["ridge_risk"], c["gd_risk"] = c["gd_risk"], c["ridge_risk"]

    run("reorder: swap two cells", reorder)
    run("score change: ridge_risk x 1.05 in one cell", score)
    run("membership change: one cell relabelled to dev seed 3", membership)
    run("membership change: one cell dropped", drop)
    run("label flip: one r = 0.5 cell relabelled r = 2", label)
    run("label flip: ridge and GD risks swapped in one cell", swap_estimators)
    return tests


def main():
    grid_path, summ_path, out_path = sys.argv[1:4]
    rec = json.load(open(grid_path))
    summ = json.load(open(summ_path))
    rel = os.path.relpath(os.path.abspath(grid_path), PKG)
    h = sha256(grid_path)
    ok, checks, re = validate(rec, summ, summ.get("input", {}).get(rel), h)
    ct = corruptions(rec, summ)
    record = {"validator": "validate/validate_evaluation.py",
              "inputs": {rel: h, os.path.relpath(os.path.abspath(summ_path), PKG): sha256(summ_path)},
              "passed": ok and all(t["rejected"] for t in ct), "checks": checks, "corruption_tests": ct,
              "recomputed": {"primary_endpoint": re["paired_difference"]["mean"], "ci95": re["paired_difference"]["ci95"],
                             "positive_seeds": re["paired_difference"]["positive_seeds"], "outcome": re["outcome"],
                             "mechanism_pass": re["mechanism_pass"], "grid_edge_cells_total": re["grid_edge_cells_total"]}}
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "recomputed": record["recomputed"],
                      "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "unrejected": [t["name"] for t in ct if not t["rejected"]]}, indent=1))


if __name__ == "__main__":
    main()
