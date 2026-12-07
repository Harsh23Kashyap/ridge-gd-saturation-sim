#!/bin/sh
# Sealed evaluation run. Refuses to start if the seal is missing or any sealed file changed.
set -e
PKG="$(cd "$(dirname "$0")/.." && pwd)"
PY="$PKG/environment/.venv/bin/python"
cd "$PKG/../../toolkit"
python3 -m prt heavy -- "$PY" "$PKG/scripts/receipt.py" results/receipts/evaluation.json.gz -- \
  "$PY" scripts/run_grid.py --sealed --rs 0.5,2 --ns 128,256,512,1024,2048 --seeds 1000:1019 --out results/evaluation.json
cd "$PKG"
"$PY" scripts/analyze.py results/evaluation.json results/evaluation-summary.json --sealed
