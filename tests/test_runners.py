import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(__file__)
SCRIPTS = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, SCRIPTS)
import run_grid  # noqa: E402

SMALL = ["--rs", "2", "--ns", "16,32", "--seeds", "0:1", "--d", "20"]


def test_grid_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_grid.main(SMALL + ["--out", "results/x.json", "--sealed", "--pkg", str(tmp_path)])


def test_grid_refuses_on_changed_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("a")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"f.txt": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        run_grid.main(SMALL + ["--out", "results/x.json", "--sealed", "--pkg", str(tmp_path)])


def test_grid_refuses_overwrite(tmp_path):
    run_grid.main(SMALL + ["--out", "results/x.json", "--pkg", str(tmp_path)])
    rec = json.loads((tmp_path / "results" / "x.json").read_text())
    assert len(rec["cells"]) == 4
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_grid.main(SMALL + ["--out", "results/x.json", "--pkg", str(tmp_path)])


def test_analyze_paired_difference(tmp_path):
    sys.path.insert(0, SCRIPTS)
    import analyze
    run_grid.main(["--rs", "0.5,2", "--ns", "16,32,64", "--seeds", "0:2", "--d", "20", "--out", "g.json", "--pkg", str(tmp_path)])
    s = analyze.summarise(json.loads((tmp_path / "g.json").read_text()))
    assert s["paired_difference"]["positive_seeds"][1] == 3
    assert s["per_r"]["2.0"]["gd_below_ridge_cells"][1] == 9
