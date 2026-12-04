"""Fixed November17 reconstructed weather forecast, independent of production selection."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from datetime import datetime
from pathlib import Path
from statistics import median

import numpy as np

from fdmr_adapters import gefs
from fdmr_plugins.river_routing import runoff

helper_path = Path(__file__).parents[1] / "storm_runoff" / "run.py"
spec = importlib.util.spec_from_file_location("storm_runoff_scoring", helper_path)
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)
HOUR = 3600


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp(value):
    return int(datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp())


def crps(members, observed):
    """Empirical ensemble CRPS, members×times against one observed series."""
    values, truth = np.asarray(members), np.asarray(observed)
    if values.ndim != 2 or truth.shape != (values.shape[1],) or not np.isfinite(values).all() or not np.isfinite(truth).all():
        raise ValueError("CRPS needs complete matched member/observation support")
    return np.mean(np.abs(values - truth), axis=0) - .5 * np.mean(np.abs(values[:, None] - values[None, :]), axis=(0, 1))


def ensemble_score(values, observed):
    lo, hi = np.quantile(values, [.1, .9], axis=0)
    return {"empirical_ensemble_crps": float(crps(values, observed).mean()),
            "raw_central80_interval_coverage": float(np.mean((observed >= lo) & (observed <= hi))),
            "raw_central80_interval_mean_width": float(np.mean(hi - lo)),
            "member_count": len(values)}


def observed_hourly(data, site, start, hours):
    result = np.full(hours, np.nan)
    for row in data["stage_iv"]:
        first = max(0, (row["end"] - 86400 - start) // HOUR)
        last = min(hours, (row["end"] - start) // HOUR)
        value = row["areas"][site]
        if first < last:
            if value["selected_cells"] <= 0 or value["valid_cells"] != value["selected_cells"]:
                raise ValueError("partial Stage IV spatial support")
            if np.isfinite(result[first:last]).any():
                raise ValueError("overlapping Stage IV daily records")
            result[first:last] = value["mm"] / 24
    if not np.isfinite(result).all() or np.any(result < 0):
        raise ValueError("missing observation rainfall cannot initialize or verify this experiment")
    return result


def route(rains, spin, hours, parameters, base):
    retention = runoff.retention_mm(parameters["curve_number"])
    tail = len(runoff.unit_hydrograph(parameters["lag_hours"]))
    members, budgets = [], []
    for rain in rains:
        if len(rain) != spin + hours or not np.isfinite(rain).all() or np.any(rain < 0):
            raise ValueError("runoff needs complete nonnegative initialization and forecast rain")
        excess = runoff.storm_runoff(rain, lambda _: retention)
        q = np.asarray(runoff.flow_m3s(excess + [0.] * tail, parameters["area_km2"], parameters["lag_hours"]))
        generated = float(sum(excess) * parameters["area_km2"] * 1000)
        routed = float(q.sum() * HOUR)
        if not np.isclose(generated, routed, rtol=1e-12, atol=1e-6):
            raise ValueError("routing failed full-tail volume conservation")
        members.append(q[spin:spin + hours] + base)
        budgets.append({"rain_with_initialization_mm": float(sum(rain)),
                        "generated_runoff_with_initialization_mm": float(sum(excess)),
                        "retained_or_abstracted_with_initialization_mm": float(sum(rain) - sum(excess)),
                        "generated_volume_with_initialization_m3": generated,
                        "full_routed_volume_m3": routed,
                        "routed_before_origin_m3": float(q[:spin].sum() * HOUR),
                        "routed_during_forecast_m3": float(q[spin:spin + hours].sum() * HOUR),
                        "routed_after_forecast_tail_m3": float(q[spin + hours:].sum() * HOUR)})
    return np.asarray(members), budgets


def run(cycle_path, data_path, plan_path, output, antecedent_cycle_path=None, antecedent_plan_path=None):
    if output.exists():
        raise ValueError("experiment output must be new")
    plan = json.loads(plan_path.read_bytes())
    data = json.loads(data_path.read_bytes())
    if data["plan_sha256"] != sha(plan_path):
        raise ValueError("data and frozen plan differ")
    cycle = gefs.load_cycle(cycle_path)
    origin, issue = stamp(plan["origin_utc"]), stamp(plan["forecast_issue_utc"])
    hours, spin = plan["hours"], plan["spin_up_hours"]
    if (cycle.issue != issue or not cycle.complete or cycle.members != gefs.MEMBERS
            or gefs.areas_fingerprint(cycle.areas) != gefs.areas_fingerprint(data["areas"])):
        raise ValueError("forecast issue/member/area identity differs from plan")
    sources = cycle.manifest["sources"]
    expected = {f"{m}-{lead:03d}" for m in gefs.MEMBERS for lead in range(6, 385, 6)}
    if set(sources) != expected or any(r["source_modified_at"] is None or r["source_modified_at"] > origin for r in sources.values()):
        raise ValueError("historical source Last-Modified does not support publication by origin")
    if cycle.eligible(origin, origin + hours * HOUR):
        raise ValueError("reconstructed archive unexpectedly claims historical operational eligibility")
    antecedent = antecedent_plan = None
    if (antecedent_cycle_path is None) != (antecedent_plan_path is None):
        raise ValueError("antecedent cycle and separate frozen plan are both required")
    if antecedent_cycle_path is not None:
        antecedent_plan = json.loads(antecedent_plan_path.read_bytes())
        antecedent = gefs.load_cycle(antecedent_cycle_path)
        if (antecedent_plan["original_plan_sha256"] != sha(plan_path)
                or antecedent.issue != stamp(antecedent_plan["antecedent_forecast_issue_utc"])
                or antecedent.manifest["horizon_hours"] != antecedent_plan["antecedent_horizon_hours"]
                or not antecedent.complete or antecedent.members != gefs.MEMBERS
                or gefs.areas_fingerprint(antecedent.areas) != gefs.areas_fingerprint(data["areas"])
                or stamp(antecedent_plan["replacement_start_utc"]) + antecedent_plan["replacement_hours"] * HOUR != origin):
            raise ValueError("antecedent cycle or plan identity mismatch")
        prior_sources = antecedent.manifest["sources"]
        expected_prior = {f"{m}-{lead:03d}" for m in gefs.MEMBERS for lead in range(6, 25, 6)}
        if set(prior_sources) != expected_prior or any(r["source_modified_at"] is None or r["source_modified_at"] > origin for r in prior_sources.values()):
            raise ValueError("antecedent source publication is not supported by origin")
    observed, flags = scoring.hourly_gauge(data["gauge_rows_cfs"])
    before = sorted(t for t in observed if origin - 72 * HOUR <= t < origin)[-24:]
    if len(before) < 24 or origin - before[-1] > 3 * HOUR:
        raise ValueError("insufficient supported pre-origin persistence baseline")
    base = median(observed[t] for t in before)
    result = {"schema": 1, "classification": plan["classification"], "plan_sha256": sha(plan_path),
              "data_sha256": sha(data_path), "forecast_manifest_sha256": sha(cycle_path / "manifest.json"),
              "code_sha256": {"run": sha(__file__), "scoring": sha(helper_path), "runoff": sha(runoff.__file__)},
              "issue": issue, "origin": origin, "end": origin + hours * HOUR,
              "complete_at": cycle.complete_at, "historically_operationally_eligible": False,
              "source_last_modified_range": [min(r["source_modified_at"] for r in sources.values()), max(r["source_modified_at"] for r in sources.values())],
              "source_records": len(sources), "gauge_excluded_qualifiers": flags,
              "gauge_approval_statuses": sorted(set(str(r["approval_status"]) for r in data["gauge_rows_cfs"])),
              "baseline_m3s": base, "baseline_hour_starts": before, "rain": {}, "flow": {}, "water_accounting": {},
              "limitations": ["Forecasts and revised observations were reconstructed today; Last-Modified is not proof of a forecast archive actually held at origin.",
                  "Five nearby catchments each select one coarse0.5degree GEFS cell; some share a cell, and are not independent tests.",
                  "APCP includes frozen precipitation as liquid equivalent; this lowland experiment assumes immediate liquid precipitation.",
                  "GEFS six-hour and StageIV daily totals are spread uniformly for runoff; subdaily rain timing is unresolved.",
                  "The zero-tail comparison isolates missingweek2forcing using the sameGEFSweek1, not an authentic historicalNWSoperationalrun.",
                  "The observed-rain oracle is not a forecast. Raw ensemble ranges are uncalibrated; one origin cannot establish14day skill.",
                  "Flow scores use shared supported hours; gapped windows cannot identify complete storm volume, peak or recession."]}
    trajectories = {"hour_start": origin + np.arange(hours) * HOUR,
                    "observed_flow": np.array([observed.get(origin + i * HOUR, np.nan) for i in range(hours)])}
    if antecedent is not None:
        result["classification"] = antecedent_plan["classification"]
        result["antecedent_sensitivity"] = {"plan_sha256": sha(antecedent_plan_path),
            "forecast_manifest_sha256": sha(antecedent_cycle_path / "manifest.json"),
            "issue": antecedent.issue, "replacement_hours": antecedent_plan["replacement_hours"],
            "source_last_modified_range": [min(r["source_modified_at"] for r in prior_sources.values()),
                                            max(r["source_modified_at"] for r in prior_sources.values())]}
    flow_rain = None
    for area in data["areas"]:
        site = area["site"]
        truth = observed_hourly(data, site, origin - spin * HOUR, spin + hours)
        forecast = cycle.hourly(site, origin, hours)
        if not np.isfinite(forecast).all():
            raise ValueError("GEFS does not cover the exact requested forecast window")
        truncated = forecast.copy()
        truncated[:, 168:] = 0
        cases = {"gefs_14day": forecast, "gefs_7day_then_missing_zero": truncated}
        site_result = {"selected_gefs_cells": cycle.manifest["coverage"]["c00"]["selected_cells"][site], "totals": {}, "native_daily": {}}
        for window, first in (("full14day", 0), ("week2", 168)):
            observed_total = float(truth[spin + first:].sum())
            site_result["totals"][window] = {"observed_allocated_mm": observed_total, "models": {}}
            for name, values in cases.items():
                sums = values[:, first:].sum(axis=1)
                site_result["totals"][window]["models"][name] = {
                    "ensemble_mean_mm": float(sums.mean()), "mean_error_mm": float(sums.mean() - observed_total),
                    "member_q10_q50_q90_mm": np.quantile(sums, [.1, .5, .9]).tolist(),
                    "empirical_crps_mm": float(crps(sums[:, None], np.array([observed_total]))[0])}
        days = [r for r in data["stage_iv"] if origin <= r["end"] - 86400 and r["end"] <= origin + hours * HOUR]
        daily_truth = np.array([r["areas"][site]["mm"] for r in days])
        site_result["native_daily"] = {"ends": [r["end"] for r in days], "observed_mm": daily_truth.tolist(), "models": {}}
        for name, values in cases.items():
            daily = np.stack([values[:, (r["end"] - 86400 - origin) // HOUR:(r["end"] - origin) // HOUR].sum(axis=1) for r in days], axis=1)
            error = daily.mean(axis=0) - daily_truth
            site_result["native_daily"]["models"][name] = {"ensemble_mean_daily_mm": daily.mean(axis=0).tolist(),
                "rmse_mm": float(np.sqrt(np.mean(error ** 2))), "bias_mm": float(error.mean()), **ensemble_score(daily, daily_truth)}
        result["rain"][site] = site_result
        trajectories["rain_" + site] = forecast
        trajectories["observed_rain_" + site] = truth[spin:]
        if site == "catchment:dry-creek-mokelumne":
            initial = truth[:spin].copy()
            if antecedent is not None:
                gap = antecedent_plan["replacement_hours"]
                replacement_start = origin - gap * HOUR
                # Verify that the unchanged observed part uses only fully ended
                # daily buckets. The straddling final bucket is never retained.
                retained_rows = [r for r in data["stage_iv"] if origin - spin * HOUR < r["end"] <= replacement_start]
                if not retained_rows or retained_rows[-1]["end"] != replacement_start:
                    raise ValueError("antecedent replacement does not align with the last ended observation bucket")
                prior = antecedent.hourly(site, replacement_start, gap)
                if not np.isfinite(prior).all():
                    raise ValueError("missing antecedent forecast rain")
                replacement = prior.mean(axis=0)
                result["antecedent_sensitivity"].update({"original_retrospective_init_last20h_mm": float(initial[-gap:].sum()),
                                                       "forecast_estimated_init_last20h_mm": float(replacement.sum())})
                initial[-gap:] = replacement
            trajectories["flow_initialization_rain"] = initial
            init = np.broadcast_to(initial, (31, spin))
            flow_rain = {name: np.concatenate((init, values), axis=1) for name, values in cases.items()}
            flow_rain["observed_rain_oracle"] = np.concatenate((initial, truth[spin:]))[None, :]
    if flow_rain is None:
        raise ValueError("Dry Creek weather area absent")
    flows = {}
    for name, rains in flow_rain.items():
        flows[name], result["water_accounting"][name] = route(rains, spin, hours, plan["flow_parameters"], base)
    flows["preorigin_flow_persistence"] = np.full((1, hours), base)
    for window, first in (("full14day", 0), ("week2", 168)):
        start = origin + first * HOUR
        means = {name: values[:, first:].mean(axis=0).tolist() for name, values in flows.items()}
        score = scoring.score_cohort(observed, means, start, hours - first, base)
        indices = [(t - origin) // HOUR for t in score.get("matched_hour_starts", [])]
        if indices:
            truth = np.array([observed[origin + i * HOUR] for i in indices])
            for name, values in flows.items():
                score["models"][name].update(ensemble_score(values[:, indices], truth))
        result["flow"][window] = score
    trajectories.update({"flow_" + name: value for name, value in flows.items()})
    output.mkdir(parents=True)
    (output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False))
    np.savez_compressed(output / "trajectories.npz", **trajectories)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cycle", "data", "plan", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--antecedent-cycle", type=Path)
    parser.add_argument("--antecedent-plan", type=Path)
    args = parser.parse_args()
    run(args.cycle, args.data, args.plan, args.output, args.antecedent_cycle, args.antecedent_plan)
