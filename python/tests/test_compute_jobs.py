"""Portable job inputs and result checks, without a native model installation."""
import copy
import json
from pathlib import Path
import sqlite3

import numpy as np
import pytest

from fdmr_runner import compute_jobs as jobs


def database(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as db:
        db.executescript("""
            CREATE TABLE series(id INTEGER, source TEXT, site TEXT, parameter TEXT);
            CREATE TABLE obs(series_id INTEGER, t INTEGER, value REAL, qualifier TEXT);
            CREATE TABLE channel_measurements(source TEXT, site TEXT, t INTEGER,
                flow REAL, area REAL, width REAL, velocity REAL);
            INSERT INTO series VALUES(1, 'test', 'test', 'discharge');
            INSERT INTO obs VALUES(1, 0, 12, 'approved');
        """)


@pytest.fixture
def sources(tmp_path):
    region, data = tmp_path / "region", tmp_path / "data"
    region.mkdir()
    data.mkdir()
    (region / "region.toml").write_text('id="test"\n')
    (region / "river.json").write_text('{"gauges_m": {}}')
    for name in jobs.DATA_FILES:
        path = data / name
        if path.suffix == ".sqlite":
            database(path)
        else:
            path.write_text("{}" if path.suffix == ".json" else "site,time_utc,qualifier\n")
    (data / "river_geometry.json").write_bytes((region / "river.json").read_bytes())
    return region, data


def prepared(tmp_path, sources):
    region, data = sources
    root = tmp_path / "payload"
    job = jobs.prepare_payload(jobs.KIND, root, region=region, data=data)
    return job, root


def test_snapshot_includes_committed_wal_without_changing_source(tmp_path, sources):
    region, data = sources
    source = data / "observations.sqlite"
    with sqlite3.connect(source) as live:
        live.execute("PRAGMA journal_mode=WAL")
        live.execute("PRAGMA wal_autocheckpoint=0")
        live.execute("INSERT INTO obs VALUES(1, 900, 37, 'approved')")
        live.commit()
        before = source.read_bytes()
        assert source.with_name(source.name + "-wal").stat().st_size > 0
        job, root = prepared(tmp_path, sources)
        assert source.read_bytes() == before
        snapshot = root / job["data"] / "observations.sqlite"
        with sqlite3.connect(snapshot) as copied:
            assert copied.execute("SELECT value FROM obs WHERE t=900").fetchone() == (37.,)
        assert not snapshot.with_name(snapshot.name + "-wal").exists()
        evidence = json.loads((root / "inputs/provenance.json").read_text())
        assert evidence["files"]["data/observations.sqlite"]["method"] == "sqlite-backup"
        assert len(evidence["files"]) == 9
        assert job["experiment"] == "release-20260408"


@pytest.mark.parametrize("element", [0, -1, float("inf"), float("nan"), True, "1000"])
def test_invalid_size_is_rejected_before_copy(tmp_path, sources, element):
    region, data = sources
    with pytest.raises(ValueError, match="positive and finite"):
        jobs.prepare_payload(jobs.KIND, tmp_path / "payload", region=region, data=data, element_m=element)
    assert not (tmp_path / "payload").exists()


@pytest.mark.parametrize("extra", [{"run": Path("run")}, {"observations": Path("db")}, {"solver_days": 14}])
def test_irrelevant_options_are_not_silently_ignored(tmp_path, sources, extra):
    region, data = sources
    with pytest.raises(ValueError, match="do not apply"):
        jobs.prepare_payload(jobs.KIND, tmp_path / "payload", region=region, data=data, **extra)


def test_unsupported_salinity_is_explicit_and_does_not_stage(tmp_path, sources):
    region, data = sources
    with pytest.raises(ValueError, match="portable staged inputs"):
        jobs.prepare_payload("own-salinity-replay", tmp_path / "payload", region=region, data=data)
    assert not (tmp_path / "payload").exists()


def test_missing_and_changed_geometry_refused(tmp_path, sources):
    region, data = sources
    (data / "river_geometry.json").write_text("different")
    with pytest.raises(ValueError, match="geometry"):
        jobs.prepare_payload(jobs.KIND, tmp_path / "payload", region=region, data=data)
    assert not (tmp_path / "payload").exists()
    (data / "river_geometry.json").unlink()
    with pytest.raises(FileNotFoundError):
        jobs.prepare_payload(jobs.KIND, tmp_path / "payload", region=region, data=data)


def test_rejects_nonempty_staging_without_overwrite(tmp_path, sources):
    region, data = sources
    root = tmp_path / "payload"
    root.mkdir()
    (root / "keep").write_text("unchanged")
    with pytest.raises(ValueError, match="empty"):
        jobs.prepare_payload(jobs.KIND, root, region=region, data=data)
    assert (root / "keep").read_text() == "unchanged"


def symlink(link, target, directory=False):
    try:
        link.symlink_to(target, target_is_directory=directory)
    except (OSError, NotImplementedError):
        pytest.skip("OS does not permit test symlink creation")


def test_source_symlink_refused(tmp_path, sources):
    region, data = sources
    path = data / "input_gaps.json"
    path.unlink()
    target = tmp_path / "outside.json"
    target.write_text("{}")
    symlink(path, target)
    with pytest.raises(ValueError, match="linked"):
        jobs.prepare_payload(jobs.KIND, tmp_path / "payload", region=region, data=data)


def test_parent_symlink_refused(tmp_path, sources):
    region, data = sources
    symlink(tmp_path / "linked-data", data, directory=True)
    with pytest.raises(ValueError, match="linked"):
        jobs.prepare_payload(jobs.KIND, tmp_path / "payload", region=region, data=tmp_path / "linked-data")


@pytest.mark.parametrize("mutate", [
    lambda j: j.update(command=["sh", "-c", "false"]),
    lambda j: j.update(schema=True),
    lambda j: j.update(experiment="another-date"),
    lambda j: j.update(region="../region"),
    lambda j: j.update(region="/etc"),
    lambda j: j.update(data="inputs/../data"),
    lambda j: j["options"].update(shell=True),
    lambda j: j["options"].update(element_m=float("nan")),
])
def test_manifest_rejects_unknown_options_and_path_escape(tmp_path, sources, mutate):
    job, root = prepared(tmp_path, sources)
    mutate(job)
    with pytest.raises(ValueError):
        jobs.validate_job(job, root)


def test_staged_database_must_be_standalone_and_have_schema(tmp_path, sources):
    job, root = prepared(tmp_path, sources)
    path = root / job["data"] / "observations.sqlite"
    sidecar = path.with_name(path.name + "-wal")
    sidecar.write_bytes(b"leftover")
    with pytest.raises(ValueError, match="standalone"):
        jobs.validate_job(job, root)
    sidecar.unlink()
    with sqlite3.connect(path) as db:
        db.execute("DROP TABLE channel_measurements")
    with pytest.raises(ValueError, match="channel_measurements"):
        jobs.validate_job(job, root)


def test_command_uses_only_fixed_script_and_fresh_output(tmp_path, sources):
    job, root = prepared(tmp_path, sources)
    code = tmp_path / "trusted-code"
    script = code / "tools/validation/river_operations/run.py"
    script.parent.mkdir(parents=True)
    script.write_text("# trusted harness")
    output = tmp_path / "results"
    argv = jobs.command(job, root, output, code, "/trusted/python")
    assert argv == ["/trusted/python", str(script), str(root / "inputs/region"),
                    str(root / "inputs/data"), str(output), "--element-m", "1000.0"]
    assert not output.exists()
    with pytest.raises(ValueError, match="outside"):
        jobs.command(job, root, root / "results", code, "/trusted/python")
    output.mkdir()
    with pytest.raises(ValueError, match="fresh"):
        jobs.command(job, root, output, code, "/trusted/python")


def result_fixture(output):
    output.mkdir()
    result = {"schema": 1, "origin": jobs.ORIGIN, "geometry_cutoff": jobs.GEOMETRY_CUTOFF,
              "experiment": jobs.RESULT_EXPERIMENT, "element_m": 1000., "limitations": ["conditional hindcast"],
              "source_sha256": {name: "0" * 64 for name in jobs.DATA_FILES}, "gauges": []}
    arrays = {}
    for k in range(5):
        site = str(k)
        scores = {"matched_pairs": 2,
                  "hourly_or_quarter_hour": {name: {"pairs": 2, "rmse_m3s": 1., "mae_m3s": 1., "bias_m3s": 0.}
                                             for name in jobs.PREDICTORS},
                  "predictor_classification": {"reconstruction_not_independent": "not_independent_reconstruction"}}
        result["gauges"].append({"site": site, "windows": {name: copy.deepcopy(scores)
                                 for name in ("release_pulse", "later_storm")}})
        arrays[f"{site}_times"] = np.array([jobs.ORIGIN, jobs.ORIGIN + 900])
        arrays[f"{site}_observed_m3s"] = np.array([10., 12.])
        for name in jobs.PREDICTORS:
            field = "reconstruction_m3s" if name == "reconstruction_not_independent" else f"{name}_m3s"
            arrays[f"{site}_{field}"] = np.array([10., 11.])
    (output / "results.json").write_text(json.dumps(result))
    np.savez_compressed(output / "trajectories.npz", **arrays)
    return result, arrays


def test_result_requires_all_gauges_and_matched_windows(tmp_path, sources):
    job, _ = prepared(tmp_path, sources)
    output = tmp_path / "results"
    result, arrays = result_fixture(output)
    jobs.validate_result(job, output)
    result["gauges"][0]["windows"]["later_storm"]["matched_pairs"] = 0
    (output / "results.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="matched scores"):
        jobs.validate_result(job, output)


def test_result_rejects_wrong_origin_and_nonfinite_json(tmp_path, sources):
    job, _ = prepared(tmp_path, sources)
    output = tmp_path / "results"
    result, _ = result_fixture(output)
    result["origin"] += 3600
    (output / "results.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="requested diagnostic"):
        jobs.validate_result(job, output)
    result["origin"] = jobs.ORIGIN
    result["bad_score"] = float("nan")
    (output / "results.json").write_text(json.dumps(result))
    with pytest.raises(ValueError):
        jobs.validate_result(job, output)


def test_result_rejects_mismatched_scoring_cohorts(tmp_path, sources):
    job, _ = prepared(tmp_path, sources)
    output = tmp_path / "results"
    result, _ = result_fixture(output)
    result["gauges"][0]["windows"]["release_pulse"]["hourly_or_quarter_hour"]["persistence"]["pairs"] = 1
    (output / "results.json").write_text(json.dumps(result))
    with pytest.raises(ValueError, match="mismatched metrics"):
        jobs.validate_result(job, output)


@pytest.mark.parametrize("damage", ["missing", "shape", "infinite", "timestamp", "object"])
def test_result_rejects_missing_or_corrupt_trajectories(tmp_path, sources, damage):
    job, _ = prepared(tmp_path, sources)
    output = tmp_path / "results"
    _, arrays = result_fixture(output)
    key = "0_release_and_tributaries_m3s"
    if damage == "missing":
        arrays.pop(key)
    elif damage == "shape":
        arrays[key] = np.array([1.])
    elif damage == "infinite":
        arrays[key] = np.array([1., np.inf])
    elif damage == "timestamp":
        arrays["0_times"] = np.array([2, 1])
    else:
        arrays[key] = np.array([{}, {}], dtype=object)
    np.savez_compressed(output / "trajectories.npz", **arrays)
    with pytest.raises((ValueError, KeyError)):
        jobs.validate_result(job, output)
