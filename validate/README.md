# validate

`validate_evaluation.py`: an independent check of `results/evaluation.json`, written from PROTOCOL.md and the raw cells. It imports only numpy and the standard library, nothing from `src/` or `scripts/`. It recomputes D and every summary value to 1e-9 and rejects 6 planted corruptions.

Run from the package folder:

```
environment/.venv/bin/python -B validate/validate_evaluation.py results/evaluation.json results/evaluation-summary.json "$(mktemp -d)/validation.json"
```

The saved record is `results/evaluation-validation.json` (passed, 10 of 10 checks).
