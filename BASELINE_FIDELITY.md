# Baseline fidelity

Written on 2026-12-02 before the baseline ran. The Verdict section was appended after the run.

## Reported

The paper releases no code, outputs, logs or checkpoints and runs no numerical experiment, so there is nothing to replay. The reported quantities are rate exponents of 1/n for the excess risk over the power-law class, from Section 5 (Corollaries 5.2 to 5.4 and the Figure 1 table, page 13 of arXiv 2509.17251v2):

- a = 2, r = 2 (r > 1): tuned GD reaches n^(-8/9), exponent 0.889; ridge is lower bounded by n^(-4/5), exponent 0.800, for every lambda, on some instance of the class. Ordering: GD risk below ridge risk, with the gap growing in n.
- a = 2, r = 0.5 ((a-1)/(2a) = 0.25 <= r <= 1): ridge and GD both reach n^(-2/3), exponent 0.667. Ordering: no rate gap.

Constants are unspecified, so only exponents and the ordering are checkable.

## Ours

- Separately implemented NumPy simulation (`src/sim.py`), not the authors' code (none exists).
- Finite dimension d = 2000 stands in for the infinite-dimensional class; lam_i = i^-a exactly; Gaussian design; sigma^2 = 1.
- Instance: w*_i = i^-(a(2r-1)+1)/2. With this choice the source norm sum_i lam_i^(1-2r) w*_i^2 = sum_i 1/i is of order log d (about 8.2 at d = 2000), so the instance sits at the boundary of the class, which is where the ridge lower bound for r > 1 lives (paper, Section 5). This instance is our choice; the paper's own hard instances in Appendix F were not read.
- GD is replaced by its gradient flow limit (filter 1 - exp(-tau mu_j) on sample eigenvalues mu_j); the paper names gradient flow as the limit of GD with small stepsize.
- Risk is the exact expectation over label noise for each design draw; the only randomness is the design.
- Tuning is oracle: each estimator takes its risk-minimising level on a 91-point log grid, reg in [1e-7, 1e2] for ridge, tau = 1/reg for flow. The paper's comparison is "ridge at any lambda against GD at a tuned t", so oracle tuning on both sides is the strongest fair version.
- Development slice: seeds 0 to 4, n in {128, 256, 512, 1024, 2048}, a = 2, r in {0.5, 2}. No evaluation seed is touched.

## Tolerance

Stated before running:

1. Ordering at r = 2: tuned GD risk below tuned ridge risk at every n for all 5 development seeds (25 of 25 cells).
2. Fitted exponent (negative slope of log mean risk on log n over the 5 values of n): within 0.10 of the predicted value for both estimators at both r (4 numbers).
3. Gap at r = 2: fitted GD exponent minus fitted ridge exponent positive.
4. No tuned level on a grid edge.

Within tolerance means all four hold. If item 2 fails while items 1 and 3 hold, the ordering is reproduced but the finite-n exponents are off; that is recorded as partial and the design is reviewed before the seal.

## Verdict

Run: `scripts/run_grid.py --rs 0.5,2 --ns 128,256,512,1024,2048 --seeds 0:4 --out results/baseline-dev.json` under `prt heavy`, 50 cells in 35.3 s (receipt `results/receipts/baseline-dev.json.gz`, summary `results/baseline-dev-summary.json`). Label: actual local execution, development slice.

| check | result | tolerance | pass |
|---|---|---|---|
| 1. GD below ridge at r = 2 | 25 of 25 cells | 25 of 25 | yes |
| 2. fitted exponent, r = 0.5, ridge | 0.655 (predicted 0.667) | within 0.10 | yes |
| 2. fitted exponent, r = 0.5, GD | 0.657 (predicted 0.667) | within 0.10 | yes |
| 2. fitted exponent, r = 2, ridge | 0.805 (predicted 0.800) | within 0.10 | yes |
| 2. fitted exponent, r = 2, GD | 0.936 (predicted 0.889) | within 0.10 | yes |
| 3. GD minus ridge exponent at r = 2 | 0.132 | positive | yes |
| 4. tuned level on a grid edge | 0 of 50 cells | 0 | yes |

Verdict: within tolerance on all four items. The paper's ordering is reproduced on this instance at n from 128 to 2048. Two observations outside the tolerance list: at r = 0.5 GD is also below ridge in 24 of 25 cells, by about 3 to 4% in mean risk (a constant factor, no slope gap); and the measured r = 2 gap of 0.132 is larger than the predicted 0.089, so finite n overstates the asymptotic gap on this instance.
