# Gap

Source: arXiv 2509.17251v2 (Wu, Bartlett, Kakade, Lee, Yu; COLT 2026). Read at express depth: 15 of 55 pages in full, 40 skimmed (see READ_COVERAGE.json).

## Demonstrated

- By proof only, no experiments. Setting: well-specified linear regression in a separable Hilbert space, subgaussian whitened covariates (Assumption 1), excess risk in the Sigma norm.
- Theorem 3.2: for every problem with ||w*||^2_Sigma at most b sigma^2, early-stopped GD's risk is at most a constant times the risk of ridge at any lambda, with high probability. The constant depends on sigma_x^2 and b and is not given.
- Section 5, power-law class (lam_i of order i^-a, source condition with exponent r): for r > 1 ridge is lower bounded by n^(-2a/(1+2a)) on some instance, while tuned GD reaches n^(-2ar/(1+2ar)). At a = 2, r = 2 that is exponent 0.800 for ridge against 0.889 for GD. For (a-1)/(2a) <= r <= 1 the two share the rate 2ar/(1+2ar).
- Section 4 (theorem statements only, skimmed): GD also matches or beats one-pass SGD on this class, with SGD's lower bound n^(-2r) below r = (a-1)/(2a).

## Reproducible here

- Ridge and gradient flow risks on a Gaussian power-law design have closed forms given the SVD of X, so the noise expectation is exact and only the design is random. One cell (n = 2048, d = 2000) takes 2.7 s on this laptop (one timing run).
- Checkable: the ordering GD below ridge for r > 1, the fitted exponents over n in 128 to 2048, and the growth of the ridge to GD risk ratio with n. Not checkable: the unspecified constants of Theorem 3.2, the infinite-dimensional statement, and the paper's own hard instances (Appendix F not read).

## Weakness

- All comparisons are rates up to unspecified constants. Section 6 says the bounds are "tight in rates but can be loose in constant factors". Nothing in the paper says at what n the r > 1 saturation of ridge shows up as an actual risk gap, or how large the gap is at practical n.
- The ridge lower bound for r > 1 is a "there exists an instance" statement; the paper does not show the gap on a stated explicit instance.

## Prior work

- Closest paper met in the reading: Zou, Wu, Braverman, Gu, Kakade (2021), "The benefits of implicit regularization from SGD in least squares problems", cited in the paper for SGD against ridge comparisons; it also states instance-wise results in rates and constants, not finite-n measurements.
- The paper itself cites a prior result that GD's risk is within a factor 1.69 of ridge under an isotropic prior; that is a Bayesian average, not the power-law instance tested here.
- No later work was searched (quick depth).

## Outcomes

- Useful: on an explicit boundary instance, the tuned ridge to tuned GD risk ratio grows with n at r = 2 with a slope near the predicted 0.089 and stays flat at r = 0.5. That would put a measured finite-n size on the saturation gap the paper proves only in rate.
- Tie: the ratio slope at r = 2 is inside the equivalence margin of the r = 0.5 slope; then at n up to 2048 the saturation is not visible on this instance, which is itself a finding about where the rate statement starts to bite.
- Failure: the simulation cannot reproduce the shared exponent at r = 0.5 within tolerance, meaning finite d or the grid distorts the rates and no comparison is trustworthy.
