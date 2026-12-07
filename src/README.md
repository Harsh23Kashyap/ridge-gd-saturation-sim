# src

`sim.py`: the simulation. Draws a Gaussian power-law design, computes the exact noise-averaged risk of ridge and gradient flow from one SVD, and tunes both by oracle over a 91-point grid. Sealed by PROTOCOL.md; do not edit.

Used by `scripts/run_grid.py`; tested by `tests/test_sim.py` (`cd environment && .venv/bin/python -m pytest -q ../tests`).
