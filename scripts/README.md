# scripts

- `run_grid.py`: runs a grid of (r, n, seed) cells into one new JSON file; `--sealed` refuses to start if `results/freeze.json` does not match the files on disk.
- `analyze.py`: summarises a grid file (fitted exponents, ordering, the paired endpoint D).
- `receipt.py`: runs one command and writes a gzip receipt through the toolkit.
- `run_evaluation.sh`: the sealed evaluation, `sh scripts/run_evaluation.sh` from the package folder. It refuses to overwrite `results/evaluation.json`.

All four are sealed by PROTOCOL.md. They need `environment/.venv` (`cd environment && uv sync --frozen`) and the toolkit at `../../toolkit`.
