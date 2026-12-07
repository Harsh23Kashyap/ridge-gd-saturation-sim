# Environment

Needs uv (any recent release; 0.11.31 was used) and network access to PyPI once.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly what `uv.lock` records (numpy 2.3.5, pytest 8.4.2 and their dependencies) into `environment/.venv`. The runner scripts in `scripts/` also import `prt` from the toolkit directory two levels above the package, used only for the seal check, receipts and no-overwrite file opening.
