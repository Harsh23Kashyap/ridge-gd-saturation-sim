# Feasibility

## Tools

- macOS (Darwin 25.6.0, Apple silicon), CPU only.
- uv 0.11.31 (Homebrew); environment Python 3.13.14 chosen by uv under `requires-python = ">=3.12,<3.15"`.
- numpy 2.3.5, pytest 8.4.2 (pins in `environment/pyproject.toml`, full resolution in `environment/uv.lock`, 8 packages).

## Install commands actually used

```
cd environment
uv lock
uv sync
```

## Inputs

- No downloaded data or code. The design matrices are generated from `numpy.random.default_rng(seed)`, so every input is fixed by the seed, the numpy version and `src/sim.py`.
- Paper: arXiv 2509.17251v2, PDF sha256 9e00440ff93b7ce6819f2ffb7759a4aedfa25d3bb23f50b6b7b5c179c882dceb (read only, not an input to the code).

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 5 passed. The tests check the closed-form ridge risk against 4000 Monte Carlo noise draws (within 3%), the gradient flow risk against explicit small-step GD over 2000 noise draws (within 5%), the zero-regularization limits, the predicted exponents and the slope fit.
- One cell at n = 2048, d = 2000 took 2.7 s (one timing run, seed 0). The 50-cell development baseline and a 10-seed evaluation over the same grid are therefore a few minutes each.
- Memory: the largest arrays are 2048 by 2000 doubles (about 33 MB).
