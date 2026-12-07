# Findings

Paper: arXiv 2509.17251v2 (Wu, Bartlett, Kakade, Lee, Yu, COLT 2026). Question: on one explicit power-law instance (a = 2, d = 2000, n from 128 to 2048), does the ridge saturation the paper proves for r > 1 show up as a growing gap between tuned ridge and tuned gradient descent, and is that gap absent at r = 0.5?

## Primary result

Label: actual local execution, then separately implemented local validation and clean rerun.

- Endpoint D (per-seed slope of log(ridge risk / GD risk) on log n at r = 2, minus the same slope at r = 0.5, averaged over seeds): 0.124, 95% t interval [0.115, 0.133], SD 0.0198, over 20 of 20 seeds.
- Seeds with a positive difference: 20 of 20. The protocol's rule for outcome A (lower bound above 0 and at least 15 of 20 positive) is met.
- The interval half-width is 0.009, below the 0.03 precision floor set in the protocol, so the result is not inconclusive.
- The paper's rates give a target of 0.089. That value lies below the interval: on this instance the measured gap is larger than the asymptotic rates predict, by 0.035. The sign agrees with the paper; the size does not match the asymptotic value at these finite n and d. This is read as a difference in setup (finite n up to 2048, d = 2000, one instance), not as evidence against the theorem, which is an asymptotic rate statement.

## Control beside it

- At r = 0.5, where the paper predicts equal rates, the mean ratio slope is -0.002 (SD 0.0087) against a predicted 0.
- At r = 2 alone, the mean ratio slope is 0.122 against a predicted 0.089.
- GD had lower risk than ridge in 100 of 100 cells at each r.

## Mechanism check

The protocol required the ridge tuning slope to sit at least 0.10 below the GD slope at r = 2, and the two to be within 0.10 at r = 0.5. Both held.

- r = 2: ridge -0.427 (predicted -0.400), GD -0.153 (predicted -0.222), gap 0.274.
- r = 0.5: ridge -0.678, GD -0.658 (predicted -0.667 each), gap 0.020.
- The GD tuning slope at r = 2 (-0.153) is shallower than predicted (-0.222). This is the largest single departure from the paper's rates in the run.

Fitted risk exponents against the paper's rates: r = 0.5 ridge 0.658 and GD 0.656 (0.667 each); r = 2 ridge 0.774 (0.800) and GD 0.897 (0.889). Tuned levels at a grid edge: 0 of 200 cells.

## Checks on the result

- Independent validator (numpy and the standard library only, no producer code imported): 10 of 10 checks passed, D recomputed to within 1e-9, and 6 of 6 planted corruptions rejected.
- Clean rerun of all 200 cells: maximum relative difference in the four risk fields 0, tuned grid index mismatches 0 of 200, D identical.

## What failed

- No run failed. Before the seal, the first mechanism check (share of risk from the top 5 bias directions) did not separate the estimators on the development seeds (0.998 against 0.980) and was replaced by the tuning-level slopes. That change happened before any evaluation seed was generated.
- A first rerun launch exited with code 2 before Python started (a shell alias on env); it wrote nothing.

## Limits

- One instance (a = 2, r in {0.5, 2}), finite d = 2000 and n up to 2048. The paper's statement is about rates as n grows in infinite dimension; this run does not test its constants or its own hard instances (Appendix F was not read).
- Gradient descent is simulated as gradient flow (the small-step limit), with oracle tuning for both estimators over a 91-point grid.
- The reading was express depth: 15 of 55 pages read, 40 skimmed.
- The rerun reused the locked environment instead of building a fresh one, which the protocol asked for.

## Unrun

- Rerun in a freshly built environment: `cd environment && UV_PROJECT_ENVIRONMENT=.venv-fresh uv sync --frozen`, then the rerun command recorded in results/rerun.json with that interpreter.
- Ideas 2 to 4: GD against step-decay SGD, the Theorem 3.2 constant, and negative ridge.
- A novelty search for later numerical work on the saturation gap.
