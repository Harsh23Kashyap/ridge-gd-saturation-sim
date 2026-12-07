"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def close(a, b):
    return abs(a - b) <= 1e-12 * max(1.0, abs(b))


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")

    ev_path = os.path.join(PKG, "results", "evaluation.json")
    ev = json.load(open(ev_path))
    summary = json.load(open(os.path.join(PKG, "results", "evaluation-summary.json")))
    if data["source"]["cells_sha256"] != hashlib.sha256(open(ev_path, "rb").read()).hexdigest():
        problems.append("cells sha256 differs")
    for k in ("a", "d", "ns", "rs"):
        if data["instance"][k] != ev[k]:
            problems.append(f"instance {k} differs")
    pd = summary["paired_difference"]
    if not close(data["paired_difference"]["mean"], pd["mean"]) or any(not close(x, y) for x, y in zip(data["paired_difference"]["ci95"], pd["ci95"])):
        problems.append("paired difference differs")

    cells = {(c["seed"], c["r"], c["n"]): c for c in ev["cells"]}
    if len(data["seeds"]) * len(ev["rs"]) * len(ev["ns"]) != len(cells):
        problems.append("cell count differs")
    for s in data["seeds"]:
        slopes = {}
        for r in ev["rs"]:
            st = s["settings"][str(r)]
            xs, ys = [], []
            for row in st["rows"]:
                src = cells.get((s["seed"], r, row["n"]))
                if src is None:
                    problems.append(f"seed {s['seed']} r {r} n {row['n']} not in cells")
                    continue
                for k in ("ridge_risk", "gd_risk", "ridge_reg", "gd_tau"):
                    if row[k] != src[k]:
                        problems.append(f"seed {s['seed']} r {r} n {row['n']} {k} differs")
                xs.append(math.log(src["n"]))
                ys.append(math.log(src["ridge_risk"] / src["gd_risk"]))
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            slopes[r] = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
            if not close(st["ratio_slope"], slopes[r]):
                problems.append(f"seed {s['seed']} r {r} slope differs")
        if not close(s["d"], slopes[ev["rs"][1]] - slopes[ev["rs"][0]]):
            problems.append(f"seed {s['seed']} D differs")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
