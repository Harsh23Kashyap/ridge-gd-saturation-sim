"""Check a seed sheet saved from the bench against the site's data.json.

Usage: python3 tools/check_export.py <sheet.json> [data.json]
Run from the package folder or the website folder. Exit 0 if the sheet matches, 1 otherwise.
"""
import hashlib
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def slope(xs, ys):
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def check(sheet, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for k in ("schema", "package_version", "data_sha256"):
        if sheet.get(k) != data.get(k):
            problems.append(f"{k} differs from data.json")
    if sheet.get("kind") != "seed-sheet":
        problems.append("kind is not seed-sheet")
    claim_ids = {c["id"] for c in data["claims"]}
    if not sheet.get("claim_ids") or not set(sheet["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in data.json")
    if sheet.get("source") != data["source"] or sheet.get("instance") != data["instance"]:
        problems.append("source or instance differs")
    seeds = {s["seed"]: s for s in data["seeds"]}
    ref = seeds.get(sheet.get("seed"))
    if ref is None:
        return problems + ["seed not in data.json"]
    if sheet.get("setting") not in ref["settings"]:
        problems.append("setting not in data.json")
    if sheet.get("settings") != ref["settings"] or sheet.get("d") != ref["d"]:
        problems.append("seed values differ from data.json")
    slopes = {}
    for r, st in (sheet.get("settings") or {}).items():
        rows = st["rows"]
        slopes[r] = slope([math.log(x["n"]) for x in rows], [math.log(x["ridge_risk"] / x["gd_risk"]) for x in rows])
        if abs(slopes[r] - st["ratio_slope"]) > 1e-9:
            problems.append(f"ratio slope at r = {r} does not follow from its rows")
    if len(slopes) == 2 and abs((slopes["2.0"] - slopes["0.5"]) - sheet["d"]) > 1e-9:
        problems.append("D does not follow from the two slopes")
    cmp = sheet.get("compare") or {}
    if cmp.get("seed") not in seeds or cmp.get("d") != seeds[cmp["seed"]]["d"]:
        problems.append("compare seed differs from data.json")
    return problems


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sheet = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next((p for p in CANDIDATES if os.path.exists(p)), None)
    if data_path is None:
        print("FAIL no data.json found; build the site first")
        sys.exit(1)
    problems = check(sheet, json.load(open(data_path)))
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else f"PASS (seed {sheet.get('seed')})")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
