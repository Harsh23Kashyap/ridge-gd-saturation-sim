# Data and licenses

## Data

- No external dataset. Every design matrix and label vector is synthetic, drawn by `src/sim.py` with `numpy.random.default_rng(seed)` from the Gaussian power-law model defined in arXiv 2509.17251v2 (Section 2 and equation 3).
- Seeds 0 to 4: development slice (baseline and pre-seal checks). Seeds 1000 to 1019: sealed evaluation cohort. Every look is logged in `results/exposure-ledger.md`.
- Outputs in `results/` are our own and fall under the MIT license in LICENSE.

## The paper

Wu, Bartlett, Kakade, Lee and Yu, "Risk Comparisons in Linear Regression: Implicit Regularization Dominates Explicit Regularization", https://arxiv.org/abs/2509.17251v2, arXiv non-exclusive distribution license 1.0. The PDF and LaTeX source are not included in this package; only rate values and definitions are restated, with section references.

## Code

- Our code (`src/`, `scripts/`, `tests/`, `validate/`, `website/` sources): MIT, see LICENSE. No upstream code exists for the paper, and none is copied.
- Python dependencies, pinned in `environment/uv.lock`: numpy 2.3.5 (BSD-3-Clause) and pytest 8.4.2 (MIT), with pytest's own dependencies under their licenses. Installed by `uv sync --frozen`, not shipped.
- Site build tools from npm: Vite (MIT) and TypeScript (Apache-2.0), pinned in `website/package-lock.json`. Build-time only; not shipped in `website/dist/`.
