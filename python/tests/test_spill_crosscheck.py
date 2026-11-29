"""What floats, on standard cases (#114): our side of the OpenDrift
cross-check (tools/validation/spill_crosscheck) still gives the exact
answers it gave when the two were last run together (results.json).
OpenDrift itself is not run here: it is GPL-2 only and runs as its own program."""

import importlib.util
import json
import math
from pathlib import Path

import pytest

pytest.importorskip("fdmr_py")

HERE = Path(__file__).resolve().parents[2] / "tools" / "validation" / "spill_crosscheck"


def load():
    spec = importlib.util.spec_from_file_location("spill_crosscheck_run", HERE / "run.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.mark.parametrize("name", ["wind", "eddy", "stokes"])
def test_what_floats_ends_where_it_did_beside_opendrift(name, tmp_path):
    run = load()
    kept = json.loads((HERE / "results.json").read_text(encoding="utf-8"))["cases"][name]
    end = run.ours(run.CASES[name], tmp_path)
    assert math.dist(end, kept["ours_m"]) < 1.0
    assert math.dist(end, run.CASES[name]["exact"]) < 1.0
    # and OpenDrift, when last run, was within 10 m of it
    assert kept["ours_from_opendrift_m"] < 10.0
