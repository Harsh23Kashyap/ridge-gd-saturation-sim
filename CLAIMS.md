# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are JSON paths into files in this package.

## C1 (actual local execution)

On one power-law instance (a = 2, d = 2000, n from 128 to 2048), the tuned ridge to GD risk ratio grew faster with n at r = 2 than at r = 0.5: the slope difference D was 0.124, 95% interval [0.115, 0.133], over 20 seeds.

Evidence: results/evaluation-summary.json#/paired_difference/mean, results/evaluation-summary.json#/paired_difference/ci95, results/evaluation-validation.json#/recomputed/primary_endpoint

## C2 (actual local execution)

All 20 of 20 seeds showed a positive difference, which meets the protocol's rule for outcome A (lower bound above 0 and at least 15 of 20 positive).

Evidence: results/evaluation-summary.json#/paired_difference/positive_seeds, PROTOCOL.md

## C3 (actual local execution)

The paper's rates predict D = 0.089; the measured gap is larger by 0.035 on this finite instance, so the sign agrees and the size does not match the asymptotic value.

Evidence: results/evaluation-summary.json#/per_r/2.0/ratio_slope_predicted, results/evaluation-summary.json#/paired_difference/mean

## C4 (actual local execution)

In the control at r = 0.5, where the paper predicts equal rates, the mean ratio slope was -0.002 (SD 0.0087) against a predicted 0.

Evidence: results/evaluation-summary.json#/per_r/0.5/ratio_slope_mean, results/evaluation-summary.json#/per_r/0.5/ratio_slope_sd

## C5 (actual local execution)

GD had lower risk than ridge in 100 of 100 cells at each value of r.

Evidence: results/evaluation-summary.json#/per_r/0.5/gd_below_ridge_cells, results/evaluation-summary.json#/per_r/2.0/gd_below_ridge_cells

## C6 (actual local execution)

Tuning slopes at r = 2 were -0.427 for ridge (predicted -0.400) and -0.153 for GD (predicted -0.222); at r = 0.5 they were -0.678 and -0.658 (predicted -0.667), so the mechanism check passed.

Evidence: results/evaluation-summary.json#/per_r/2.0/tuning_slope, results/evaluation-summary.json#/per_r/0.5/tuning_slope

## C7 (actual local execution)

Fitted risk exponents were 0.658 (ridge) and 0.656 (GD) at r = 0.5 against 0.667, and 0.774 (ridge, predicted 0.800) and 0.897 (GD, predicted 0.889) at r = 2.

Evidence: results/evaluation-summary.json#/per_r/0.5/fitted_exponent, results/evaluation-summary.json#/per_r/2.0/fitted_exponent

## C8 (separately implemented local validation)

An independent validator recomputed D from the raw cells without importing the producer code, passed 10 of 10 checks and rejected 6 of 6 planted corruptions.

Evidence: results/evaluation-validation.json#/recomputed, results/evaluation-validation.json#/corruption_tests

## C9 (clean rerun)

A clean rerun of all 200 cells reproduced every risk with a maximum relative difference of 0 and 0 of 200 tuned grid index mismatches; it reused the locked environment rather than a freshly built one.

Evidence: results/rerun.json#/observed

## C10 (unrun)

Not tested: the paper's infinite-dimensional statement, its constants and its own hard instances; the instance has finite d = 2000 and n up to 2048, and GD is simulated as gradient flow with oracle tuning.

Evidence: PROTOCOL.md

