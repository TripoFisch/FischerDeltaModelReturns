"""Frozen runoff structure diagnostic; no fitted coefficients or production edits."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from statistics import median
import tomllib

from fdmr_plugins.river_routing import runoff

HOUR = 3600
CFS = 0.028316846592


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def hourly_gauge(rows):
    """Four distinct native quarter-hours; any flagged/invalid value is missing."""
    grouped = {}
    flags = Counter()
    for row in rows:
        flag = row.get("qualifier")
        if flag not in (None, "", []):
            flags[str(flag)] += 1
            continue
        if row["value"] in (None, ""):
            continue
        value = float(row["value"]) * CFS
        if not math.isfinite(value) or value < 0 or row["t"] % 900:
            continue
        hour = row["t"] // HOUR * HOUR
        native = grouped.setdefault(hour, {})
        if row["t"] in native:
            raise ValueError("duplicate gauge native timestamp")
        native[row["t"]] = value
    return {t: sum(v.values()) / 4 for t, v in grouped.items()
            if set(v) == {t + k * 900 for k in range(4)}}, dict(flags)


def event_labels(rain):
    labels = []
    current = None
    number = 0
    dry = runoff.DRY_GAP_H
    for value in rain:
        if not math.isfinite(value) or value < 0:
            raise ValueError("missing rain is not a dry hour")
        if value > 0:
            if current is None:
                current = number
                number += 1
            dry = 0
        else:
            dry += 1
            if dry >= runoff.DRY_GAP_H:
                current = None
        labels.append(current)
    return labels


def trace(rain, retention, labels=None):
    """Independent cumulative-CN accounting, optionally holding episodes fixed."""
    labels = event_labels(rain) if labels is None else labels
    if len(labels) != len(rain):
        raise ValueError("event partition and rain must have equal support")
    events = {}
    excess = []
    for i, (amount, label) in enumerate(zip(rain, labels)):
        if amount <= 0:
            excess.append(0.0)
            continue
        if label is None:
            raise ValueError("positive rain outside the supplied event partition")
        event = events.setdefault(label, {"first_wet_hour": i, "last_wet_hour": i,
                                         "rain_mm": 0.0, "runoff_mm": 0.0, "wet_hours": 0})
        event["last_wet_hour"] = i
        event["wet_hours"] += 1
        event["rain_mm"] += amount
        p = event["rain_mm"]
        q = (p - 0.2 * retention) ** 2 / (p + 0.8 * retention) if p > 0.2 * retention else 0.0
        excess.append(q - event["runoff_mm"])
        event["runoff_mm"] = q
    for event in events.values():
        event["retained_or_abstracted_mm"] = event["rain_mm"] - event["runoff_mm"]
    return excess, list(events.values())


def timing(values, base, complete):
    if not complete:
        return {"status": "gapped_window", "peak_hour": None, "half_recession_hour": None}
    high = max(values)
    peaks = [i for i, value in enumerate(values) if abs(value - high) <= 1e-12]
    if high <= base or len(peaks) != 1:
        return {"status": "flat_or_tied_peak", "peak_hour": None, "half_recession_hour": None}
    peak = peaks[0]
    if peak in (0, len(values) - 1):
        return {"status": "edge_peak", "peak_hour": None, "half_recession_hour": None}
    threshold = base + (high - base) / 2
    crossing = next((i for i in range(peak + 1, len(values)) if values[i] <= threshold), None)
    return {"status": "identified" if crossing is not None else "tail_censored",
            "peak_hour": peak, "half_recession_hour": crossing}


def score_cohort(observed, predictions, start, hours, base):
    indices = [i for i in range(hours) if start + i * HOUR in observed
               and all(values[i] is not None and math.isfinite(values[i]) for values in predictions.values())]
    if not indices:
        return {"matched_hours": 0, "total_hours": hours, "status": "no_common_support", "models": {}}
    obs = [observed[start + i * HOUR] for i in indices]
    obs_timing = timing(obs, base, len(indices) == hours)
    models = {}
    for name, values in predictions.items():
        pred = [values[i] for i in indices]
        errors = [p - o for p, o in zip(pred, obs)]
        pt = timing(pred, base, len(indices) == hours)
        models[name] = {
            "rmse_m3s": math.sqrt(sum(e * e for e in errors) / len(errors)),
            "mae_m3s": sum(abs(e) for e in errors) / len(errors),
            "bias_m3s": sum(errors) / len(errors),
            "covered_total_volume_m3": sum(pred) * HOUR,
            "covered_storm_excess_volume_m3": sum(max(0, p - base) for p in pred) * HOUR,
            "covered_peak_m3s": max(pred), "timing": pt,
            "peak_error_hours": (pt["peak_hour"] - obs_timing["peak_hour"]
                                 if pt["peak_hour"] is not None and obs_timing["peak_hour"] is not None else None),
            "half_recession_error_hours": (pt["half_recession_hour"] - obs_timing["half_recession_hour"]
                if pt["half_recession_hour"] is not None and obs_timing["half_recession_hour"] is not None else None),
        }
    return {"matched_hours": len(indices), "total_hours": hours,
            "matched_hour_starts": [start + i * HOUR for i in indices],
            "observed_covered_total_volume_m3": sum(obs) * HOUR,
            "observed_covered_storm_excess_volume_m3": sum(max(0, o - base) for o in obs) * HOUR,
            "observed_covered_peak_m3s": max(obs), "observed_timing": obs_timing,
            "models": models}


def run(data_path, plan_path, output):
    if output.exists():
        raise ValueError("output must be new")
    d = json.loads(data_path.read_text())
    plan = tomllib.loads(plan_path.read_text())
    if d["plan_sha256"] != sha(plan_path):
        raise ValueError("prepared data and diagnostic plan differ")
    c = d["catchment"]
    assert (c["area_km2"], c["cn"]["average"], c["lag_h"], runoff.DRY_GAP_H) == (
        plan["area_km2"], plan["curve_number"], plan["lag_hours"], plan["dry_gap_hours"])
    gauge, flags = hourly_gauge(d["gauge_rows_cfs"])
    nwm = {r["t"]: r["value"] for r in d["nwm_rows_m3s"]
           if r["value"] is not None and math.isfinite(r["value"]) and r["value"] >= 0 and r["t"] % HOUR == 0}
    retention = runoff.retention_mm(c["cn"]["average"])
    result = {"schema": 1, "classification": plan["classification"], "data_sha256": sha(data_path),
              "plan_sha256": sha(plan_path), "code_sha256": {"run.py": sha(__file__),
              "production_runoff.py": sha(runoff.__file__)}, "catchment": {k: c[k] for k in (
                  "area_km2", "cn", "lag_h", "outlet_comid", "flow_length_km", "slope_pct")},
              "retention_mm": retention, "initial_abstraction_mm": 0.2 * retention,
              "gauge_nonempty_qualifiers_excluded": flags, "gauge_native_points_per_hour": 4,
              "nwm_source_vintage": d["nwm_source_vintage"], "windows": {},
              "limitations": ["Known future observed rain and revised flow; not issued forecast skill.",
                  "No parameter fitted; event-partition case is a causal code diagnostic, not proposed production physics.",
                  "CN estimates direct storm runoff; fixed measured base is added for total-discharge comparison.",
                  "NWM is an operational analysis and may incorporate measurements; full independence is not established.",
                  "Covered-only volume and maximum cannot establish a whole event budget or peak when gauge hours are missing."]}
    trajectories = {}
    for w in d["windows"]:
        start, end = w["start"], w["end"]
        hours = (end - start) // HOUR
        lead = (start - w["spin_start"]) // HOUR
        stage = [r["mm"] / 24 for r in w["stage_iv"] for _ in range(24)]
        mrms = [r["millimetres"] for r in w["mrms"]]
        if len(stage) != lead + hours or len(mrms) != hours:
            raise ValueError("incomplete rainfall time support")
        daily = [sum(mrms[i:i + 24]) / 24 for i in range(0, hours, 24) for _ in range(24)]
        rains = {"stage_iv": stage, "mrms_daily": stage[:lead] + daily,
                 "mrms_hourly": stage[:lead] + mrms,
                 "mrms_hourly_daily_partition": stage[:lead] + mrms}
        before = [gauge[t] for t in range(start - plan["baseline_hours"] * HOUR, start, HOUR) if t in gauge]
        if len(before) < plan["minimum_baseline_hours"]:
            raise ValueError("insufficient supported pre-origin gauge baseline")
        base = median(before)
        flows, ledger = {}, {}
        for name, rain in rains.items():
            labels = event_labels(rains["mrms_daily"]) if name.endswith("daily_partition") else None
            excess, events = trace(rain, retention, labels)
            if labels is None:
                original = runoff.storm_runoff(rain, lambda _: retention)
                if any(abs(a - b) > 1e-10 for a, b in zip(excess, original)):
                    raise AssertionError("diagnostic CN trace disagrees with production")
            tail = len(runoff.unit_hydrograph(c["lag_h"]))
            q = runoff.flow_m3s(excess + [0.0] * tail, c["area_km2"], c["lag_h"])
            full_m3 = sum(excess) * c["area_km2"] * 1000
            if not math.isclose(sum(q) * HOUR, full_m3, rel_tol=1e-12, abs_tol=1e-6):
                raise AssertionError("unit hydrograph loses generated runoff")
            flows[name] = [base + value for value in q[lead:lead + hours]]
            ledger[name] = {"rain_mm_evaluation": sum(rain[lead:]), "rain_mm_with_spinup": sum(rain),
                "generated_runoff_mm_with_spinup": sum(excess),
                "retained_or_abstracted_mm_with_spinup": sum(rain) - sum(excess),
                "generated_volume_m3_with_spinup": full_m3, "full_outlet_volume_m3": sum(q) * HOUR,
                "outlet_volume_before_evaluation_m3": sum(q[:lead]) * HOUR,
                "outlet_volume_in_evaluation_m3": sum(q[lead:lead + hours]) * HOUR,
                "remaining_outlet_tail_volume_m3": sum(q[lead + hours:]) * HOUR,
                "event_count": len(events), "events": events}
        flows["persistence"] = [base] * hours
        raw_nwm = [nwm.get(t) for t in range(start, end, HOUR)]
        nwm_storm = []
        for t in range(start, end, HOUR):
            prior = [nwm.get(t - i * HOUR) for i in range(plan["nwm_storm_lookback_hours"] + 1)]
            nwm_storm.append(base + prior[0] - min(prior) if all(v is not None for v in prior) else None)
        cohorts = {"cn_and_simple": score_cohort(gauge, flows, start, hours, base),
                   "nwm_raw_matched": score_cohort(gauge, {**flows, "nwm_raw": raw_nwm}, start, hours, base),
                   "nwm_storm_matched": score_cohort(gauge, {**flows, "nwm_raw": raw_nwm,
                       "nwm_storm": nwm_storm}, start, hours, base)}
        result["windows"][w["name"]] = {"start": start, "end": end, "pre_origin_baseline_m3s": base,
            "pre_origin_supported_hours": len(before), "cohorts": cohorts, "water_accounting": ledger}
        trajectories[w["name"]] = {"start": start, "step_s": HOUR,
            "observed": [gauge.get(t) for t in range(start, end, HOUR)],
            "models": {**flows, "nwm_raw": raw_nwm, "nwm_storm": nwm_storm}}
    output.mkdir()
    (output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    (output / "trajectories.json").write_text(json.dumps(trajectories, indent=2, allow_nan=False) + "\n")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--plan", type=Path, default=Path(__file__).with_name("plan.toml"))
    args = p.parse_args()
    run(args.data, args.plan, args.output)
