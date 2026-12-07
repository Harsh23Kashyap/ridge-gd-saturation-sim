# Ideas

## Candidates

1. Finite-n size of the ridge saturation gap. Measure the slope of log(tuned ridge risk / tuned GD risk) against log n at a = 2, r = 2, where the paper predicts 0.889 - 0.800 = 0.089, against r = 0.5, where it predicts 0. Mechanism: ridge's bias filter reg/(mu + reg) leaves bias of order reg^2 on the top directions once r > 1, while the flow filter exp(-tau mu) decays exponentially. Cost: about 2 minutes of CPU at 10 seeds.
2. GD against one-pass SGD with step decay below r = (a-1)/(2a), for example a = 3, r = 0.1, where the paper predicts GD 0.375 against SGD 0.2. Cost: n rank-one updates per seed plus a stepsize grid; SGD risk has no closed form here, so it needs Monte Carlo over label noise and costs much more per cell.
3. Constant in Theorem 3.2 at r <= 1: the worst ratio of tuned GD to tuned ridge risk over a grid of (a, r) and n, as an empirical stand-in for the unspecified constant.
4. Negative ridge (Section 7 open problem): whether allowing reg < 0 closes the r > 1 gap on the same instance.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Zou, Wu, Braverman, Gu and Kakade (2021), "The benefits of implicit regularization from SGD in least squares problems" (cited in the paper), which compares SGD and ridge instance-wise by bounds, not by finite-n measurement. Whether a later paper already measures the saturation gap numerically is unknown.

## Chosen hypothesis

Candidate 1, because it is the cheapest test of the paper's headline r > 1 separation and its mechanism (ridge saturation) has a direct check.

- H1: on the boundary instance w*_i = i^-(a(2r-1)+1)/2 with a = 2, d = 2000, the slope of log(ridge/GD) on log n over n in {128, ..., 2048} is positive at r = 2 and larger than at r = 0.5.
- Mechanism check: saturation means ridge must shrink its regularization faster than GD to hold its bias down. The paper's tuning gives slopes of log tuned level on log n of -a/(1+2a) = -0.400 for ridge and -a/(1+2ar) = -0.222 for GD's 1/tau at r = 2, and -0.667 for both at r = 0.5. The check passes if the ridge slope is below the GD slope by at least 0.10 at r = 2 and the two are within 0.10 at r = 0.5. A first top-5-direction bias share check was dropped before the seal because on one development cell it read 0.998 for ridge and 0.980 for GD and did not separate the estimators.
- Outcomes told apart: (A) saturation visible: r = 2 slope minus r = 0.5 slope has a 95% interval above 0; (B) not visible at this n: the difference interval lies inside the equivalence margin; (C) inconclusive: neither.
