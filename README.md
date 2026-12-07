# Ridge saturation against gradient descent: a finite-sample simulation

An independent numerical study of one result in Wu, Bartlett, Kakade, Lee and Yu, "Risk Comparisons in Linear Regression: Implicit Regularization Dominates Explicit Regularization" (arXiv 2509.17251v2, COLT 2026). The paper is theory only and releases no code, so every line of code here is our own NumPy implementation of the estimators it defines.

## Question

On one explicit power-law instance (a = 2, d = 2000, n from 128 to 2048), does the ridge saturation the paper proves for r > 1 show up as a growing gap between tuned ridge and tuned gradient descent, and is that gap absent at r = 0.5, where the paper predicts equal rates?

## Finding

- Endpoint D: the per-seed slope of log(ridge risk / GD risk) on log n at r = 2, minus the same slope at r = 0.5. D = 0.124, 95% t interval [0.115, 0.133], over 20 of 20 seeds; 20 of 20 seeds positive. This meets the pre-registered rule for outcome A.
- Control: at r = 0.5 the mean ratio slope is -0.002 (SD 0.0087), against a predicted 0.
- Main limit: the paper's rates give a target of 0.089, which lies below the interval. On this finite instance the gap is larger than the asymptotic value by 0.035. The sign agrees with the paper; the size does not.
- GD had lower risk than ridge in 100 of 100 cells at each r. Mechanism check (tuning-level slopes) passed: at r = 2 ridge -0.427 and GD -0.153 (predicted -0.400 and -0.222).

Full details are in FINDINGS.md, CLAIMS.md (10 claims) and claims.json.

## What was reproduced, extended and built

- Reproduced (development seeds 0 to 4, 50 cells): the paper's ordering and rate exponents within the 0.10 tolerance on 4 of 4 baseline items (BASELINE_FIDELITY.md).
- Extended and measured (sealed protocol, seeds 1000 to 1019, 200 cells): the slope difference D above, with its control (PROTOCOL.md).
- Built: an independent validator, a clean rerun, and a static site with one measured chart and a seed bench that exports a seed sheet a checker can verify.

## How to run

Needs uv, Python 3.13 and, for the site, Node with npm. The toolkit used for seals and receipts sits two folders above this package (`../../toolkit`).

```
cd environment && uv sync --frozen && .venv/bin/python -m pytest -q ../tests && cd ..
environment/.venv/bin/python -B validate/validate_evaluation.py results/evaluation.json results/evaluation-summary.json "$(mktemp -d)/validation.json"
sh scripts/run_evaluation.sh
cd website && npm ci && npm run build && npm run check && npm run preview
```

`scripts/run_evaluation.sh` refuses to overwrite `results/evaluation.json`; the rerun commands that write to `results/rerun-1/` are in `results/rerun.json`. The preview binds 127.0.0.1.

## Evidence labels

- actual local execution: baseline, evaluation run, D and the control.
- locally frozen: PROTOCOL.md and the code it seals.
- separately implemented local validation: validate/validate_evaluation.py, 10 of 10 checks, 6 of 6 planted corruptions rejected.
- clean rerun: 200 of 200 cells, maximum relative difference 0, in the same locked environment (not rebuilt).
- locally QA checked: the site, 40 of 40 checks on the last run.
- awaiting deployment: the hosted site.
- unrun: a rerun in a freshly built environment; ideas 2 to 4 in IDEAS.md; a novelty search.

## Limits

- One instance (a = 2, r in {0.5, 2}), finite d = 2000 and n up to 2048. The paper states rates as n grows in infinite dimension; this run does not test its constants or its own hard instances.
- GD is simulated as gradient flow with oracle tuning over a 91-point grid, for both estimators.
- The paper was read at express depth: 15 of 55 pages read, 40 skimmed.

## Licenses and credits

Our code and text: MIT (LICENSE). The paper is under the arXiv non-exclusive distribution license 1.0 and is not copied here. Dependencies and design credits: THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Built by Harsh Kashyap.

An independent study of Risk Comparisons in Linear Regression: Implicit Regularization Dominates Explicit Regularization (arXiv 2509.17251v2); not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
