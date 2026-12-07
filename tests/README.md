# tests

- `test_sim.py`: closed-form ridge risk against Monte Carlo, gradient flow against explicit GD with small steps, zero-regularization limits, predicted exponents, the slope helper.
- `test_runners.py`: the runner's seal check and its refusal to overwrite outputs.

Run: `cd environment && uv sync --frozen && .venv/bin/python -m pytest -q ../tests` (9 of 9 passed on 2026-12-02).
