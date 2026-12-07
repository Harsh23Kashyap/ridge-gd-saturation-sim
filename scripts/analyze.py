"""Summarise a grid file: fitted exponents, ordering, and the paired per-seed ratio-slope endpoint.

python3 scripts/analyze.py <grid.json> <summary.json> [--sealed]   (summary must not exist yet)
"""
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import numpy as np  # noqa: E402
import sim  # noqa: E402
from prt import integrity  # noqa: E402

T975 = {4: 2.776, 9: 2.262, 14: 2.145, 19: 2.093, 29: 2.045, 39: 2.023}


def summarise(rec):
    cells = rec["cells"]
    ns = sorted(rec["ns"])
    rs = sorted(rec["rs"])
    seeds = sorted({c["seed"] for c in cells})
    by = {(c["r"], c["n"], c["seed"]): c for c in cells}
    out = {"a": rec["a"], "d": rec["d"], "ns": ns, "rs": rs, "seeds": [seeds[0], seeds[-1]], "n_seeds": len(seeds), "per_r": {}}
    ratio_slopes = {}
    for r in rs:
        pred = sim.predicted_exponents(rec["a"], r)
        mean_ridge = [np.mean([by[(r, n, s)]["ridge_risk"] for s in seeds]) for n in ns]
        mean_gd = [np.mean([by[(r, n, s)]["gd_risk"] for s in seeds]) for n in ns]
        ratio_slopes[r] = [sim.slope(ns, [by[(r, n, s)]["ridge_risk"] / by[(r, n, s)]["gd_risk"] for n in ns]) for s in seeds]
        gd_wins = sum(by[(r, n, s)]["gd_risk"] < by[(r, n, s)]["ridge_risk"] for n in ns for s in seeds)
        edges = sum(by[(r, n, s)]["ridge_edge"] or by[(r, n, s)]["gd_edge"] for n in ns for s in seeds)
        out["per_r"][str(r)] = {
            "predicted_exponent": pred,
            "fitted_exponent": {"ridge": -sim.slope(ns, mean_ridge), "gd": -sim.slope(ns, mean_gd)},
            "gd_below_ridge_cells": [int(gd_wins), len(ns) * len(seeds)],
            "grid_edge_cells": int(edges),
            "tuning_slope": {"ridge_reg": sim.slope(ns, [float(np.exp(np.mean([np.log(by[(r, n, s)]["ridge_reg"]) for s in seeds]))) for n in ns]),
                             "gd_inverse_tau": sim.slope(ns, [float(np.exp(np.mean([-np.log(by[(r, n, s)]["gd_tau"]) for s in seeds]))) for n in ns]),
                             "predicted_ridge_reg": -rec["a"] / (1 + 2 * rec["a"] * min(r, 1.0)),
                             "predicted_gd_inverse_tau": -rec["a"] / (1 + 2 * rec["a"] * r)},
            "ratio_slope_mean": float(np.mean(ratio_slopes[r])),
            "ratio_slope_sd": float(np.std(ratio_slopes[r], ddof=1)) if len(seeds) > 1 else None,
            "ratio_slope_predicted": pred["gd"] - pred["ridge"],
            "mean_risk": {"ridge": [float(x) for x in mean_ridge], "gd": [float(x) for x in mean_gd]},
        }
    if len(rs) == 2 and len(seeds) > 1:
        lo_r, hi_r = rs
        diff = np.array(ratio_slopes[hi_r]) - np.array(ratio_slopes[lo_r])
        sd = float(np.std(diff, ddof=1))
        t = T975.get(len(seeds) - 1, 2.0)
        half = t * sd / math.sqrt(len(seeds))
        out["paired_difference"] = {
            "definition": f"per-seed ratio slope at r={hi_r} minus at r={lo_r}",
            "mean": float(diff.mean()), "sd": sd, "ci95": [float(diff.mean() - half), float(diff.mean() + half)],
            "half_width": half, "positive_seeds": [int((diff > 0).sum()), len(seeds)],
        }
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    if "--sealed" in sys.argv[3:]:
        from run_grid import require_seal
        require_seal(PKG)
    with open(os.path.join(PKG, src)) as f:
        rec = json.load(f)
    out = summarise(rec)
    out["input"] = {src: integrity.sha256_file(os.path.join(PKG, src))}
    with integrity.open_new(os.path.join(PKG, dst)) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
