"""Portable salinity input closure preserves science and contains every read."""
import importlib.util
import json
from pathlib import Path
import sqlite3

import h5py
import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/portable.py"
SPEC = importlib.util.spec_from_file_location("salinity_portable", PATH)
portable = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(portable)


def fixture(tmp_path):
    root = tmp_path / "package"
    (root / "dss").mkdir(parents=True)
    (root / "dss/a.dss").write_bytes(b"frozen DSS fixture")
    (root / "gauges.sqlite").write_bytes(b"fixture; materializer does not read observations")
    with h5py.File(root / "hydro.h5", "w") as h:
        dtype = np.dtype([("name", "S10"), ("file", "S20"), ("path", "S30")])
        rows = np.array([(b"gate", b"/retired/a.dss", b"/A/B/C//1DAY/V/")], dtype=dtype)
        h.create_dataset("hydro/input/oprule_time_series", data=rows).attrs["audit"] = "retained"
        h.create_dataset("hydro/data/channel flow", data=np.arange(12).reshape(3, 2, 2))
    manifest = {"schema": 1, "kind": "salinity-input-closure", "files": {
        p.relative_to(root).as_posix(): {"sha256": portable.sha(p), "bytes": p.stat().st_size}
        for p in root.rglob("*") if p.is_file()},
        "qual_tables": {"SCALAR": [{"NAME": "run_start_date", "VALUE": "01SEP2026"},
                                    {"NAME": "run_start_time", "VALUE": "0000"}],
            "NODE_CONCENTRATION": [{"NAME": "river", "VARIABLE": "ec", "NODE_NO": "1",
                                    "FILLIN": "last", "FILE": "dss/a.dss", "PATH": "/A/B/C//1DAY/V/"}],
            "RESERVOIR_CONCENTRATION": [], "OUTPUT_CHANNEL": [], "OUTPUT_RESERVOIR": []},
        "operating_rewrites": [{"name": "gate", "before": "/retired/a.dss", "after": "dss/a.dss"}]}
    (root / "manifest.json").write_text(json.dumps(manifest))
    return root


def test_materialization_changes_paths_only_and_preserves_source(tmp_path):
    root = fixture(tmp_path)
    source = portable.sha(root / "hydro.h5")
    destination = tmp_path / "longer" / "relocated-inputs"
    result = portable.materialize(root, destination)
    assert result["qual_semantic_equality"]
    assert portable.sha(root / "hydro.h5") == source
    with h5py.File(destination / "run/output/hist_fc_mss.h5") as h:
        assert np.array_equal(h["hydro/data/channel flow"][:], np.arange(12).reshape(3, 2, 2))
        table = h["hydro/input/oprule_time_series"]
        assert table.attrs["audit"] == "retained"
        assert table[0]["file"].decode() == str(destination / "dss/a.dss")
        assert table[0]["path"] == b"/A/B/C//1DAY/V/"
    with pytest.raises(FileExistsError):
        portable.materialize(root, destination)


def test_changed_input_is_rejected_before_materializing(tmp_path):
    root = fixture(tmp_path)
    (root / "dss/a.dss").write_bytes(b"different")
    with pytest.raises(ValueError, match="changed packaged input"):
        portable.materialize(root, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_package_paths_and_unresolved_qual_values_are_rejected(tmp_path):
    with pytest.raises(ValueError, match="escapes"):
        portable.contained(tmp_path, "../outside")
    with pytest.raises(ValueError, match="unresolved"):
        portable.render_tables({"SCALAR": [{"NAME": "path", "VALUE": "${UNRESOLVED}"}]})


def test_materialization_preserves_requested_forecast_origin_basename(tmp_path):
    root = fixture(tmp_path)
    result = portable.materialize(root, tmp_path / "out", run_name="20261119T1200Z-asof")
    assert Path(result["run"]).name == "20261119T1200Z-asof"
    with pytest.raises(ValueError, match="directory name"):
        portable.materialize(root, tmp_path / "bad", run_name="../escape")


def test_pack_rebases_retired_literal_main_includes_without_mutating_sources(tmp_path):
    run, region = tmp_path / "frozen", tmp_path / "region"
    (run / "output").mkdir(parents=True)
    region.mkdir()
    retired = "/retired/live/run"
    (run / "config.inp").write_text("ENVVAR\nNAME VALUE\nSTUDYDIR " + retired +
                                   "\nDSM2MODIFIER hist_fc_mss\nEND\n")
    main = "CONFIGURATION\nconfig.inp\nEND\nPARAMETER\n" + retired + "/definitions.inp\nEND\n"
    for name in ("qual_ec.inp", "hydro.inp"):
        (run / name).write_text(main)
    (run / "definitions.inp").write_text("SCALAR\nNAME VALUE\nrun_start_date 01SEP2026\nEND\n")
    with h5py.File(run / "output/hist_fc_mss.h5", "w") as h:
        h.create_dataset("hydro/input/oprule_time_series", data=np.empty(0, dtype=[("name", "S5"), ("file", "S8")]))
    with sqlite3.connect(tmp_path / "obs.sqlite") as db:
        db.execute("CREATE TABLE fixture (value REAL)")
    before = {p.name: portable.sha(p) for p in run.glob("*.inp")}
    result = portable.pack(region, run, tmp_path / "obs.sqlite", tmp_path / "packed")
    assert result["qual_tables"]["SCALAR"] == [{"NAME": "run_start_date", "VALUE": "01SEP2026"}]
    assert {p.name: portable.sha(p) for p in run.glob("*.inp")} == before
