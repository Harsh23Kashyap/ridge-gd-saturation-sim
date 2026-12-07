"""Run a grid of (r, n, seed) cells and write one JSON file that must not exist yet.

With --sealed the runner refuses to start unless results/freeze.json matches the files on disk.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import sim  # noqa: E402
from prt import integrity  # noqa: E402


def parse_list(text, kind):
    return [kind(x) for x in text.split(",")]


def require_seal(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        sys.exit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        sys.exit("refusing to run: seal check failed: " + "; ".join(changed))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", type=float, default=2.0)
    ap.add_argument("--rs", required=True)
    ap.add_argument("--ns", required=True)
    ap.add_argument("--seeds", required=True, help="first:last inclusive")
    ap.add_argument("--d", type=int, default=2000)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sealed", action="store_true")
    ap.add_argument("--pkg", default=PKG)
    args = ap.parse_args(argv)

    if args.sealed:
        require_seal(args.pkg)
    out = os.path.join(args.pkg, args.out)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {args.out}")
    lo, hi = (int(x) for x in args.seeds.split(":"))
    rs, ns = parse_list(args.rs, float), parse_list(args.ns, int)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    progress = out + ".progress.jsonl"
    started = time.time()
    cells = []
    for r in rs:
        for n in ns:
            for seed in range(lo, hi + 1):
                c = sim.cell(args.a, r, n, args.d, seed)
                cells.append(c)
                integrity.append_progress(progress, {"r": r, "n": n, "seed": seed, "t": round(time.time() - started, 2)})
    record = {"a": args.a, "d": args.d, "rs": rs, "ns": ns, "seeds": [lo, hi], "grid": [sim.REG_GRID[0], sim.REG_GRID[-1], len(sim.REG_GRID)],
              "seconds": round(time.time() - started, 2), "cells": cells}
    with integrity.open_new(out) as f:
        json.dump(record, f, indent=1)
    print(f"wrote {args.out}: {len(cells)} cells in {record['seconds']} s")


if __name__ == "__main__":
    main()
