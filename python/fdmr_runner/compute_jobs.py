"""Allowlisted, offline research workloads for an isolated compute worker.

The first workload replays the fixed April 2026 release diagnostic. Preparing
inputs never fetches data or changes the supplied observation databases. The
worker orchestrator owns transport, resource limits and result publication.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import shutil
import sqlite3
import stat
import zipfile


KIND = "river-operations"
EXPERIMENT = "release-20260408"
REGION_FILES = ("region.toml", "river.json")
DATA_FILES = ("observations.sqlite", "discharge.csv", "cdec_observations.sqlite",
              "bear/observations.sqlite", "freeport_net/observations.sqlite",
              "river_geometry.json", "input_gaps.json")
ORIGIN = 1775631600
GEOMETRY_CUTOFF = 1775026800
RESULT_EXPERIMENT = "perfect-operations hindcast with downstream target observations withheld"
PREDICTORS = ("persistence", "release_no_lag", "release_physical_lag",
              "release_and_tributaries", "reconstruction_not_independent")


def _plain(path: Path, *, directory: bool = False) -> Path:
    """Reject symlinks/reparse junctions in the target or any parent."""
    path = Path(os.path.abspath(path))
    for part in (path, *path.parents):
        if part.is_symlink() or (hasattr(part, "is_junction") and part.is_junction()):
            raise ValueError(f"linked paths are not allowed: {part}")
    mode = path.stat().st_mode
    if not (stat.S_ISDIR(mode) if directory else stat.S_ISREG(mode)):
        raise ValueError(f"expected {'directory' if directory else 'regular file'}: {path}")
    return path


def _number(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return float(value)


def _kind(kind):
    if kind != KIND:
        raise ValueError(f"unsupported compute job kind {kind!r}; river-operations, river-budget and river-budget-components have portable staged inputs")


def _sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _database(path: Path, *, measurements: bool = False) -> None:
    """Check a standalone snapshot without migrations or creating sidecars."""
    _plain(path)
    for suffix in ("-wal", "-shm", "-journal"):
        if path.with_name(path.name + suffix).exists():
            raise ValueError(f"staged database must be a standalone snapshot: {path}")
    with sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        if db.execute("PRAGMA quick_check").fetchone() != ("ok",):
            raise ValueError(f"invalid database snapshot: {path}")
        columns = {"series": {"id", "source", "site", "parameter"},
                   "obs": {"series_id", "t", "value", "qualifier"}}
        if measurements:
            columns["channel_measurements"] = {"source", "site", "t", "flow", "area", "width", "velocity"}
        for table, expected in columns.items():
            found = {r[1] for r in db.execute(f"PRAGMA table_info({table})")}
            if not expected <= found:
                raise ValueError(f"snapshot lacks required {table} columns: {path}")


def _snapshot(source: Path, target: Path) -> None:
    """SQLite backup includes committed WAL content, unlike copying the file."""
    for suffix in ("-wal", "-shm", "-journal"):
        sidecar = source.with_name(source.name + suffix)
        if sidecar.exists() or sidecar.is_symlink():
            _plain(sidecar)
    with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as src:
        with sqlite3.connect(target) as dst:
            src.backup(dst, pages=128)
            dst.execute("PRAGMA journal_mode=DELETE")


def prepare_payload(kind: str, dest: Path, *, region: Path, data: Path | None = None,
                    run: Path | None = None, observations: Path | None = None,
                    element_m: float = 1000, solver_days: float = 21,
                    transit_plan: Path | None = None) -> dict:
    """Stage the exact offline input set; source files and live defaults stay untouched.

    ``dest`` must be absent or an empty directory. The caller owns removal of
    an incomplete staging directory if preparation raises.
    """
    if kind in ("river-budget", "river-budget-components"):
        from . import compute_river_budget
        return compute_river_budget.prepare_payload(dest, kind=kind, region=region, data=data,
            transit_plan=transit_plan, run=run, observations=observations,
            element_m=element_m, solver_days=solver_days)
    _kind(kind)
    element_m = _number(element_m, "element_m")
    if run is not None or observations is not None or solver_days != 21 or transit_plan is not None:
        raise ValueError("run, observations, solver_days and transit_plan do not apply to this workload")
    if data is None:
        raise ValueError("river-operations requires its frozen data directory")
    region, data = _plain(region, directory=True), _plain(data, directory=True)
    sources = [("region/" + name, _plain(region / name)) for name in REGION_FILES]
    sources += [("data/" + name, _plain(data / name)) for name in DATA_FILES]
    if (region / "river.json").read_bytes() != (data / "river_geometry.json").read_bytes():
        raise ValueError("region line differs from the frozen benchmark geometry")
    dest = Path(os.path.abspath(dest))
    # Check the existing parent before creating anything through it.
    _plain(dest.parent, directory=True)
    if dest.exists() or dest.is_symlink():
        _plain(dest, directory=True)
        if any(dest.iterdir()):
            raise ValueError("payload staging directory must be empty")
    else:
        dest.mkdir()
    provenance = {}
    for name, source in sources:
        target = dest / "inputs" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix == ".sqlite":
            _snapshot(source, target)
            method = "sqlite-backup"
        else:
            before = _sha(source)
            shutil.copyfile(source, target)
            if before != _sha(target) or before != _sha(source):
                raise ValueError(f"input changed while staging: {name}")
            method = "byte-copy"
        provenance[name] = {"method": method, "sha256": _sha(target), "bytes": target.stat().st_size}
    (dest / "inputs/provenance.json").write_text(json.dumps({"schema": 1, "files": provenance}, indent=2) + "\n")
    job = {"schema": 1, "kind": KIND, "experiment": EXPERIMENT,
           "region": "inputs/region", "data": "inputs/data", "options": {"element_m": element_m}}
    validate_job(job, dest)
    return job


def _relative(root: Path, value, expected: str) -> Path:
    if not isinstance(value, str) or value != expected or "\\" in value:
        raise ValueError(f"job path must be {expected!r}")
    rel = PurePosixPath(value)
    if rel.is_absolute() or any(p in ("", ".", "..") for p in rel.parts):
        raise ValueError("job paths must be contained relative paths")
    path = _plain(root / value, directory=True)
    if not path.is_relative_to(root):
        raise ValueError("job path escapes payload")
    return path


def _job_shape(job: dict) -> None:
    if not isinstance(job, dict) or set(job) != {"schema", "kind", "experiment", "region", "data", "options"}:
        raise ValueError("unknown or missing compute job fields")
    _kind(job["kind"])
    if type(job["schema"]) is not int or job["schema"] != 1 or job["experiment"] != EXPERIMENT:
        raise ValueError("unsupported compute job schema or experiment")
    if not isinstance(job["options"], dict) or set(job["options"]) != {"element_m"}:
        raise ValueError("unknown or missing workload options")
    _number(job["options"]["element_m"], "element_m")


def validate_job(job: dict, root: Path) -> None:
    """Validate schema, contained regular files and standalone database snapshots."""
    if isinstance(job, dict) and job.get("kind") in ("river-budget", "river-budget-components"):
        from . import compute_river_budget
        return compute_river_budget.validate_job(job, root)
    _job_shape(job)
    root = _plain(root, directory=True)
    region = _relative(root, job["region"], "inputs/region")
    data = _relative(root, job["data"], "inputs/data")
    for name in REGION_FILES:
        _plain(region / name)
    for name in DATA_FILES:
        path = _plain(data / name)
        if path.suffix == ".sqlite":
            _database(path, measurements=name == "observations.sqlite")
    if (region / "river.json").read_bytes() != (data / "river_geometry.json").read_bytes():
        raise ValueError("region line differs from the frozen benchmark geometry")


def command(job: dict, root: Path, output: Path, code: Path, python) -> list[str]:
    """Return argv for the trusted harness; no job-controlled executable or shell."""
    if isinstance(job, dict) and job.get("kind") in ("river-budget", "river-budget-components"):
        from . import compute_river_budget
        return compute_river_budget.command(job, root, output, code, python)
    validate_job(job, root)
    root, code = _plain(root, directory=True), _plain(code, directory=True)
    output = Path(os.path.abspath(output))
    _plain(output.parent, directory=True)
    if output.exists() or output.is_symlink():
        raise ValueError("compute output must be a fresh path")
    if output.is_relative_to(root) or output.is_relative_to(code):
        raise ValueError("output must be outside the immutable payload and code")
    script = _plain(code / "tools/validation/river_operations/run.py")
    return [str(python), str(script), str(root / job["region"]), str(root / job["data"]), str(output),
            "--element-m", str(float(job["options"]["element_m"]))]


def validate_result(job: dict, output: Path) -> None:
    """A zero exit code alone is insufficient: require the complete diagnostic."""
    if isinstance(job, dict) and job.get("kind") in ("river-budget", "river-budget-components"):
        from . import compute_river_budget
        return compute_river_budget.validate_result(job, output)
    _job_shape(job)
    output = _plain(output, directory=True)
    report = _plain(output / "results.json")
    archive = _plain(output / "trajectories.npz")
    result = json.loads(report.read_text(encoding="utf-8"))
    # Reject JSON infinities/NaNs even when a permissive producer emitted them.
    json.dumps(result, allow_nan=False)
    if not isinstance(result, dict):
        raise ValueError("result must be a diagnostic object")
    if (type(result.get("schema")) is not int or result.get("schema") != 1 or result.get("origin") != ORIGIN
            or result.get("geometry_cutoff") != GEOMETRY_CUTOFF
            or result.get("experiment") != RESULT_EXPERIMENT
            or result.get("element_m") != job["options"]["element_m"]):
        raise ValueError("result does not match the requested diagnostic")
    gauges = result.get("gauges")
    if (not isinstance(gauges, list) or len(gauges) != 5
            or any(not isinstance(g, dict) or not isinstance(g.get("site"), str) for g in gauges)
            or len({g["site"] for g in gauges}) != 5):
        raise ValueError("result must contain all five distinct downstream gauges")
    hashes = result.get("source_sha256")
    if (not isinstance(result.get("limitations"), list) or not result["limitations"]
            or not isinstance(hashes, dict) or len(hashes) != len(DATA_FILES)
            or any(not isinstance(h, str) or len(h) != 64 or any(c not in "0123456789abcdef" for c in h)
                   for h in hashes.values())):
        raise ValueError("result lacks limitations or complete input provenance")
    with zipfile.ZipFile(archive) as z:
        if any(i.file_size > 128 * 1024 * 1024 for i in z.infolist()):
            raise ValueError("trajectory array exceeds the diagnostic's size limit")
    import numpy as np

    with np.load(archive, allow_pickle=False) as values:
        for gauge in gauges:
            site = gauge["site"]
            times = values[f"{site}_times"]
            if times.ndim != 1 or len(times) < 2 or not np.isfinite(times).all() or not (np.diff(times) > 0).all():
                raise ValueError(f"invalid target timestamps for {site}")
            for name in ("observed", *PREDICTORS):
                field = "reconstruction_m3s" if name == "reconstruction_not_independent" else f"{name}_m3s"
                arr = values[f"{site}_{field}"]
                if arr.shape != times.shape or np.isinf(arr).any() or not np.isfinite(arr).any():
                    raise ValueError(f"invalid trajectory {site}/{name}")
            for window in ("release_pulse", "later_storm"):
                scores = gauge.get("windows", {}).get(window, {})
                rows = scores.get("hourly_or_quarter_hour", {})
                if scores.get("matched_pairs", 0) <= 0 or not set(PREDICTORS) <= set(rows):
                    raise ValueError(f"missing matched scores for {site}/{window}")
                if any(not isinstance(rows[name], dict) or rows[name].get("pairs") != scores["matched_pairs"]
                       or not {"rmse_m3s", "mae_m3s", "bias_m3s"} <= set(rows[name]) for name in PREDICTORS):
                    raise ValueError(f"incomplete or mismatched metrics for {site}/{window}")
                if scores.get("predictor_classification", {}).get("reconstruction_not_independent") != "not_independent_reconstruction":
                    raise ValueError("reconstruction must remain labelled as not independent")
