# Paper selection

Speed-first selection (quick depth): 2 candidates shortlisted from the professor's recent work, taken in order; the first that passed the feasibility gate was chosen. No survey beyond these 2.

Chosen paper: Risk Comparisons in Linear Regression: Implicit Regularization Dominates Explicit Regularization (arXiv 2509.17251v2).

## Candidate 1: Risk Comparisons in Linear Regression: Implicit Regularization Dominates Explicit Regularization

- Venue and year: arXiv 2509.17251, v1 2025-09-21, v2 2026-06-09; arXiv comment "Accepted for presentation at the Conference on Learning Theory (COLT) 2026".
- Authors: Jingfeng Wu, Peter L. Bartlett, Sham M. Kakade, Jason D. Lee, Bin Yu. Kakade is third of five; the author list marks Bartlett, Kakade, Lee and Yu as "Alphabetical order".
- Affiliations (from main.tex of the arXiv source, confirmed by OpenAlex): Kakade, Harvard University (and Google DeepMind per the source); Wu, Lee, Yu, UC Berkeley; Bartlett, UC Berkeley and Google DeepMind.
- Open access: https://arxiv.org/abs/2509.17251v2 (arXiv non-exclusive distribution license 1.0).
- Code: none released. The paper is pure theory; its only figure is a plot of rate exponents. A reimplementation in NumPy would be our own code.
- Data: none. Gaussian synthetic linear regression problems defined in the paper (Section 2 and equation 3); no license needed.

### Feasibility gate

- Authorship: pass (Harvard affiliation in the paper itself).
- Access: pass (arXiv PDF and LaTeX source downloaded).
- Artifact: pass with a note: no upstream code, so the experiment is a separately implemented NumPy simulation of the three estimators the paper defines (ridge, early-stopped GD, last-iterate SGD with step decay), pip only.
- Data: pass (synthetic Gaussian, generated locally).
- Compute fit: pass. Planned scale: dimension about 2000 standing in for the infinite-dimensional class, n from 128 to 2048 in 5 doublings, about 20 seeds. One SVD of a 2048 by 2000 matrix per (n, seed) gives ridge and GD risks in closed form over a grid of lambda and t; SGD is n rank-one updates. Conservative estimate under 10 minutes for the primary run, so under 20 minutes with the clean rerun. Estimate only, not measured.
- Scale where the effect still shows: the predicted gaps are slope differences on a log-log plot. Example: a = 2, r = 2 gives a GD exponent of 8/9 (about 0.889) against a ridge ceiling of 4/5 (0.8); a = 3, r = 0.1 gives GD 0.6/1.6 (0.375) against an SGD exponent of 0.2. Over a 16-fold range of n a 0.09 slope gap is a 1.28-fold risk ratio, which needs many seeds and a dimension large enough that truncation does not hide the tail. Risk: finite d and small n can blur the exponents; this is the main threat and must be checked by a pilot.
- Result: pass.

### Substance scores

- Scientific value (30): 24. Instance-wise dominance of early-stopped GD over ridge, and a GD vs SGD separation, at COLT 2026.
- Centrality (25): 22. Kakade is a co-author on a theory line (SGD and ridge risk bounds) he has worked on for years.
- Headroom (20): 14. The paper states only rates with unspecified constants and runs no numerical experiment, so a simulation that measures exponents and constant factors at finite n adds something; the paper itself says constants are loose.
- Scale invariance (15): 11. Rates are asymptotic; finite n and finite d may distort measured slopes.
- Total: 79 / 100.

## Candidate 2: Connections between Schedule-Free Optimizers, AdEMAMix, and Accelerated SGD Variants

- Venue and year: arXiv 2502.02431v1, 2025-02-04; no venue stated on arXiv.
- Authors: Depen Morwani, Nikhil Vyas, Hanlin Zhang, Sham Kakade (last author). Affiliations in the PDF: Harvard Department of Computer Science and the Kempner Institute, Harvard University.
- Open access: https://arxiv.org/abs/2502.02431v1 (CC BY 4.0).
- Code: https://github.com/DepenM/Simplified-AdEMAMix, LICENSE read: MIT, "Copyright (c) 2025 Depen Morwani". The README ships only the optimizer file.
- Data: the abstract reports "preliminary experiments on a 150m language modeling task"; not checked further.
- Feasibility gate: not fully evaluated. Candidate 1 passed first, so selection stopped here, as the speed rule requires. On the abstract alone, the primary experiment (150M-parameter language model training) does not fit a CPU-only laptop at the paper's scale.

## Why the winner won

Candidate 1 was first in order and passed every gate item with a pip-only NumPy simulation on synthetic data. Candidate 2's main experiment is a 150M-parameter language model run.
