"""Portable inputs and completion checks for the river budget comparison."""
from __future__ import annotations

import json
import math
from pathlib import Path
import shutil
import tomllib
import zipfile

from . import compute_river_operations as base


KIND = "river-budget"
EXPERIMENT = "release-20260408-water-budget-v1"
COMPONENT_KIND = "river-budget-components"
COMPONENT_EXPERIMENT = "release-20260408-component-ablation-v1"
RESULT_EXPERIMENT = "covered-volume river budget and preregistered tributary-transit hindcast"
EXTRA_FILES = ("bear/discharge.csv", "freeport_net/discharge.csv",
               "tributary_measurements.json", "preparation.json")
SITES = {"11377100", "11389500", "11390500", "11425500", "11447650"}
CASES = {"zero_transit", "historical_proxy_speed_half", "historical_proxy_speed_one", "historical_proxy_speed_double"}
COMPONENT_CASES = CASES | {"central_feather_bear_only", "central_american_only"}
BASELINES = {"persistence", "release_no_lag", "release_physical_lag"}
WINDOWS = {"release_pulse": [base.ORIGIN, 1776495600], "later_storm": [1776668400, 1777186800]}
REACHES = {"keswick_bend", "bend_colusa", "colusa_wilkins", "wilkins_verona", "verona_freeport"}
RESULT_FILES = set(base.DATA_FILES) | (set(EXTRA_FILES) - {"preparation.json"})
COMPONENT_BASIS = {
    "central_feather_bear_only": {"feather_below_yuba": "historical_proxy_speed_one",
                                 "bear": "historical_proxy_speed_one", "american": "zero_transit"},
    "central_american_only": {"feather_below_yuba": "zero_transit", "bear": "zero_transit",
                              "american": "historical_proxy_speed_one"},
}


def _plan(path, data):
    base._plain(path)
    value = tomllib.loads(path.read_text(encoding="utf-8"))
    if type(value.get("schema")) is not int or value["schema"] != 1:
        raise ValueError("Unsupported river transit plan schema")
    if value.get("measurements_file") != "tributary_measurements.json":
        raise ValueError("Transit plan must use the staged measurements file")
    measurements = base._plain(data / "tributary_measurements.json")
    if value.get("measurements_sha256") != base._sha(measurements):
        raise ValueError("Transit measurement evidence hash mismatch")
    return value


def _legacy(job):
    return {k: (base.KIND if k == "kind" else base.EXPERIMENT if k == "experiment" else v)
            for k, v in job.items() if k != "transit_plan"}


def _shape(job):
    if not isinstance(job, dict) or set(job) != {"schema", "kind", "experiment", "region", "data", "options", "transit_plan"}:
        raise ValueError("Unknown or missing river-budget job fields")
    experiments = {KIND: EXPERIMENT, COMPONENT_KIND: COMPONENT_EXPERIMENT}
    if not isinstance(job["kind"], str) or job["kind"] not in experiments or job["experiment"] != experiments[job["kind"]] or job["transit_plan"] != "inputs/transit_plan.toml":
        raise ValueError("Invalid river-budget identity or transit plan path")
    base._job_shape(_legacy(job))


def prepare_payload(dest, *, kind=KIND, region, data, transit_plan, run=None, observations=None, element_m=1000, solver_days=21):
    if kind not in (KIND, COMPONENT_KIND):
        raise ValueError("Unsupported river-budget kind")
    if run is not None or observations is not None or solver_days != 21:
        raise ValueError("run, observations and solver_days do not apply to river-budget")
    if data is None or transit_plan is None:
        raise ValueError("river-budget requires frozen data and --transit-plan")
    data = base._plain(data, directory=True)
    transit_plan = base._plain(transit_plan)
    for name in EXTRA_FILES:
        base._plain(data / name)
    _plan(transit_plan, data)
    legacy = base.prepare_payload(base.KIND, dest, region=region, data=data, element_m=element_m)
    dest = Path(dest)
    provenance_path = dest / "inputs/provenance.json"
    provenance = json.loads(provenance_path.read_text())
    for name, source in [("data/" + name, data / name) for name in EXTRA_FILES] + [("transit_plan.toml", transit_plan)]:
        target = dest / "inputs" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        before = base._sha(source)
        shutil.copyfile(source, target)
        if base._sha(source) != before or base._sha(target) != before:
            raise ValueError("River budget input changed during preparation")
        provenance["files"][name] = {"method": "byte-copy", "sha256": before, "bytes": target.stat().st_size}
    provenance_path.write_text(json.dumps(provenance, indent=2) + "\n")
    experiment = COMPONENT_EXPERIMENT if kind == COMPONENT_KIND else EXPERIMENT
    job = {**legacy, "kind": kind, "experiment": experiment, "transit_plan": "inputs/transit_plan.toml"}
    validate_job(job, dest)
    return job


def validate_job(job, root):
    _shape(job)
    root = base._plain(root, directory=True)
    base.validate_job(_legacy(job), root)
    for name in EXTRA_FILES:
        base._plain(root / job["data"] / name)
    _plan(root / job["transit_plan"], root / job["data"])


def command(job, root, output, code, python):
    validate_job(job, root)
    argv = base.command(_legacy(job), root, output, code, python)
    argv[1] = str(base._plain(Path(code) / "tools/validation/river_budget/run.py"))
    return [*argv, "--transit-plan", str(Path(root) / job["transit_plan"]),
            *(["--component-ablation"] if job["kind"] == COMPONENT_KIND else [])]


def _finite_json(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Non-finite river budget JSON")
    if isinstance(value, dict):
        for v in value.values():
            _finite_json(v)
    elif isinstance(value, list):
        for v in value:
            _finite_json(v)


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _hash(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _ledger_windows(windows):
    """Allow unresolved or uncovered budgets, but never invented coverage."""
    import numpy as np

    if not isinstance(windows, dict) or set(windows) != set(WINDOWS):
        raise ValueError("Missing reach budget windows")
    amounts = ("measured_inflow_volume_covered_m3", "measured_outflow_volume_covered_m3",
               "unresolved_storage_missing_flux_error_m3", "unresolved_mean_m3s_on_covered_support")
    for name, (start, end) in WINDOWS.items():
        row = windows[name]
        if not isinstance(row, dict) or (row.get("start"), row.get("end")) != (start, end):
            raise ValueError("Unexpected reach budget bounds")
        if not set(amounts) <= set(row):
            raise ValueError("Missing reach budget amounts")
        hours, coverage = row.get("covered_hours"), row.get("coverage_fraction")
        if (not _number(hours) or not _number(coverage) or not 0 <= coverage <= 1
                or not math.isclose(hours * 3600, coverage * (end - start), abs_tol=1e-6)):
            raise ValueError("Invalid reach budget coverage")
        intervals = np.asarray(row.get("covered_intervals_utc_seconds", []), dtype=float)
        count = row.get("covered_intervals")
        if (type(count) is not int or count < 0 or len(intervals) != count
                or (count and (intervals.shape != (count, 2) or not np.isfinite(intervals).all()
                    or (intervals[:, 1] <= intervals[:, 0]).any()
                    or (intervals[1:, 0] < intervals[:-1, 1]).any()
                    or intervals[0, 0] < start or intervals[-1, 1] > end))):
            raise ValueError("Invalid reach budget intervals")
        seconds = float((intervals[:, 1] - intervals[:, 0]).sum()) if count else 0.
        if not math.isclose(seconds, hours * 3600, abs_tol=1e-6):
            raise ValueError("Reach budget coverage differs from saved intervals")
        boundary = row.get("boundary_volume_covered_m3")
        if not isinstance(boundary, dict) or len(boundary) < 2:
            raise ValueError("Missing reach boundary volumes")
        if not hours:
            if row.get("status") != "no_common_covered_interval" or any(row.get(key) is not None for key in amounts) or any(v is not None for v in boundary.values()):
                raise ValueError("Uncovered budget must have null amounts")
            continue
        if row.get("status") != "budget_unresolved" or any(not _number(row.get(key)) for key in amounts) or any(not _number(v) for v in boundary.values()):
            raise ValueError("Incomplete covered reach budget")
        inflow, outflow, residual, mean = [row[key] for key in amounts]
        if (not math.isclose(residual, inflow - outflow, abs_tol=1e-6)
                or not math.isclose(mean * seconds, residual, abs_tol=1e-6)):
            raise ValueError("Inconsistent reach budget residual")


def _scored_series(arrays, prefix, windows, predictors):
    """Confirm counts and basic errors against the saved common cohort.

    Model skill is not a completion threshold. Negative NSE, arbitrarily poor
    errors and censored peak/recession metrics are valid scientific results.
    The fixed April experiment must still contain its requested target data.
    """
    import numpy as np

    if not isinstance(windows, dict) or set(windows) != set(WINDOWS):
        raise ValueError("Missing gauge scoring windows")
    required = {prefix + "times", prefix + "observed_m3s", *[prefix + name + "_m3s" for name in predictors]}
    if not required <= set(arrays.files):
        raise ValueError("Missing river budget case or filtered trajectory")
    times, observed = arrays[prefix + "times"], arrays[prefix + "observed_m3s"]
    if not np.isfinite(times).all() or not np.all(np.diff(times) > 0):
        raise ValueError("Invalid river budget time axis")
    predicted = {name: arrays[prefix + name + "_m3s"] for name in predictors}
    if any(a.shape != times.shape for a in [observed, *predicted.values()]):
        raise ValueError("Misaligned river budget trajectory")
    for name, (start, end) in WINDOWS.items():
        row = windows[name]
        if not isinstance(row, dict):
            raise ValueError("Missing matched river comparison")
        mask = (times >= start) & (times < end) & np.isfinite(observed)
        for values in predicted.values():
            mask &= np.isfinite(values)
        count = int(mask.sum())
        pairs, scores = row.get("matched_pairs"), row.get("hourly_or_quarter_hour")
        if type(pairs) is not int or not count or pairs != count or not isinstance(scores, dict) or set(scores) != predictors:
            raise ValueError("Missing or inconsistent matched river comparison")
        for case, values in predicted.items():
            score = scores[case]
            if not isinstance(score, dict) or type(score.get("pairs")) is not int or score["pairs"] != count:
                raise ValueError("River cases must use an identical comparison cohort")
            error = values[mask] - observed[mask]
            expected = {"rmse_m3s": float(np.sqrt(np.mean(error ** 2))),
                        "mae_m3s": float(np.mean(np.abs(error))), "bias_m3s": float(error.mean())}
            for key, value in expected.items():
                if not _number(score.get(key)) or not math.isclose(score[key], value, rel_tol=1e-8, abs_tol=1e-8):
                    raise ValueError("River error metrics differ from saved matched trajectories")


def validate_result(job, output):
    import numpy as np

    _shape(job)
    cases = COMPONENT_CASES if job["kind"] == COMPONENT_KIND else CASES
    output = base._plain(output, directory=True)
    report = json.loads(base._plain(output / "results.json").read_text())
    _finite_json(report)
    if (not isinstance(report, dict) or type(report.get("schema")) is not int or report.get("schema") != 1
            or report.get("experiment") != RESULT_EXPERIMENT or report.get("origin") != base.ORIGIN
            or report.get("geometry_cutoff") != base.GEOMETRY_CUTOFF
            or report.get("element_m") != job["options"]["element_m"]):
        raise ValueError("Unexpected river budget experiment result")
    if (not isinstance(report.get("gauges"), dict) or set(report["gauges"]) != SITES
            or not isinstance(report.get("ledgers"), dict) or set(report["ledgers"]) != REACHES):
        raise ValueError("Incomplete gauge or reach coverage")
    source_hashes = report.get("source_sha256")
    if (not isinstance(source_hashes, dict) or set(source_hashes) != RESULT_FILES
            or any(not _hash(value) for value in source_hashes.values())
            or not _hash(report.get("transit_plan_sha256"))
            or not isinstance(report.get("limitations"), list) or not report["limitations"]):
        raise ValueError("Missing river budget provenance or limitations")
    transit_report = report.get("transit_cases")
    if not isinstance(transit_report, dict):
        raise ValueError("Incomplete preregistered transit cases")
    transit = transit_report.get("cases", {})
    if not isinstance(transit, dict) or set(transit) != cases:
        raise ValueError("Incomplete preregistered transit cases")
    sources = {"feather_below_yuba", "bear", "american"}
    for case in transit.values():
        lags = case.get("source_lag_s") if isinstance(case, dict) else None
        if not isinstance(lags, dict) or set(lags) != sources or any(not _number(v) or v < 0 for v in lags.values()):
            raise ValueError("Invalid declared tributary delays")
    central = transit["historical_proxy_speed_one"]["source_lag_s"]
    for name, multiplier in (("zero_transit", 0.), ("historical_proxy_speed_half", 2.),
                             ("historical_proxy_speed_double", .5)):
        if any(central[source] <= 0 or not math.isclose(transit[name]["source_lag_s"][source],
                multiplier * central[source], rel_tol=1e-12, abs_tol=1e-9) for source in sources):
            raise ValueError("Transit delays differ from the declared speed sensitivity")
    if job["kind"] == COMPONENT_KIND and report.get("analysis_stage") != "exploratory_component_ablation_after_phase1":
        raise ValueError("Component ablation must remain explicitly exploratory")
    if job["kind"] == KIND and report.get("analysis_stage", "preregistered_primary") != "preregistered_primary":
        raise ValueError("Primary result must not contain an exploratory analysis")
    if job["kind"] == COMPONENT_KIND:
        declaration = report.get("component_ablation", {})
        if (not isinstance(declaration, dict) or declaration.get("cases") != COMPONENT_BASIS
                or declaration.get("primary_transit_plan_sha256") != report["transit_plan_sha256"]):
            raise ValueError("Missing fixed component declaration")
        for name, basis in COMPONENT_BASIS.items():
            expected = {source: transit[parent]["source_lag_s"][source] for source, parent in basis.items()}
            if transit[name].get("component_basis") != basis or transit[name].get("source_lag_s") != expected:
                raise ValueError("Component delays differ from the declared fixed cases")
    if report.get("windows") != WINDOWS:
        raise ValueError("Unexpected experiment window bounds")
    for reach in report["ledgers"].values():
        if not isinstance(reach, dict):
            raise ValueError("Missing reach budget")
        _ledger_windows(reach.get("windows"))
    if "network_ledger" in report:
        _ledger_windows(report["network_ledger"].get("windows"))
    archive = base._plain(output / "trajectories.npz")
    with zipfile.ZipFile(archive) as zipped:
        if sum(item.file_size for item in zipped.infolist()) > 256 * 1024**2:
            raise ValueError("River budget trajectories exceed the expected size")
    with np.load(archive, allow_pickle=False) as arrays:
        if not arrays.files:
            raise ValueError("Missing river budget trajectories")
        for name in arrays.files:
            a = arrays[name]
            if a.dtype.kind not in "fiu" or a.ndim != 1 or not len(a) or np.isinf(a).any():
                raise ValueError("Invalid river budget trajectory")
        for site in SITES:
            gauge = report["gauges"][site]
            if not isinstance(gauge, dict):
                raise ValueError("Missing gauge comparison")
            _scored_series(arrays, site + "_", gauge.get("windows"), cases | BASELINES)
        _scored_series(arrays, "11447650_filtered_", report["gauges"]["11447650"].get("tidally_filtered"), cases | BASELINES)
