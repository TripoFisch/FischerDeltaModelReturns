"""Preregistered hydraulic-wave transit sensitivities, not fitted travel times.

Gridley's old upstream section is a declared proxy for the lower Feather.
The three positive-speed cases are stress tests, not probabilities or solute
advection predictions. The zero case preserves the previous missing-transit
assumption as a labelled comparator. No downstream outcome enters a delay.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import sqlite3
import tomllib

import numpy as np

from fdmr_plugins.river_routing.causal import delayed


ORIGIN = 1775631600
CUTOFF = 1775026800
RECENT_SINCE = 1459666800
BASELINE_NAMES = {"feather_below_yuba", "bear", "american"}
SEGMENTS = {"feather_fsb_to_bear", "bear_gauge_to_feather",
            "feather_bear_to_sacramento", "american_gauge_to_sacramento"}
CASES = {"zero_transit": 0.0, "historical_proxy_speed_half": 0.5,
         "historical_proxy_speed_one": 1.0, "historical_proxy_speed_double": 2.0}
STATIONS = {"gridley_historical": "11407150", "bear": "11424000", "american": "11446500"}


def _positive(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return float(value)


def _hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _rows(station, name):
    rows = np.asarray(station.get("measurements", []), dtype=float)
    if (station.get("site") != STATIONS[name] or station.get("source") != "usgs"
            or rows.ndim != 2 or rows.shape[1:] != (3,) or len(rows) < 8
            or not np.isfinite(rows).all() or (rows[:, 1:] <= 0).any()
            or (rows[:, 0] >= CUTOFF).any() or (rows[:, 0] != np.floor(rows[:, 0])).any()
            or (np.diff(rows[:, 0]) < 0).any() or not station.get("provenance")):
        raise ValueError(f"invalid pre-event measurements/provenance for {name}")
    if name != "gridley_historical" and (rows[:, 0] < RECENT_SINCE).any():
        raise ValueError(f"{name} includes measurements outside the declared ten-year window")
    if name == "gridley_historical" and not (rows[:, 0].min() >= 536457600 and rows[:, 0].max() < 915148800):
        raise ValueError("Gridley proxy must remain explicitly historical 1987–1998 geometry")
    return rows


def fit_area(rows):
    """Ordinary least squares of log(area) on log(flow), using every row.

    This deliberately simple research fit is not the production hinged-shape
    selection. Its adequacy, age and extrapolation are reported rather than
    hidden behind the production channel model's recent-measurement fallback.
    """
    rows = np.asarray(rows, dtype=float)
    if rows.ndim != 2 or rows.shape[1:] != (3,) or len(rows) < 8 or not np.isfinite(rows).all() or (rows[:, 1:] <= 0).any():
        raise ValueError("at least eight finite positive flow/area measurements are required")
    x, y = np.log(rows[:, 1]), np.log(rows[:, 2])
    dx, dy = x - x.mean(), y - y.mean()
    variance = float(np.sum(dx * dx))
    if variance <= 0:
        raise ValueError("channel measurements have no flow variation")
    exponent = float(np.sum(dx * dy) / variance)
    coefficient = float(np.exp(y.mean() - exponent * x.mean()))
    if not np.isfinite([coefficient, exponent]).all() or coefficient <= 0 or exponent <= 0:
        raise ValueError("channel area fit must be finite, positive and increasing")
    residual = y - (math.log(coefficient) + exponent * x)
    total = float(np.sum(dy * dy))
    return {"area_a": coefficient, "area_b": exponent,
            "log_area_r2": 1 - float(np.sum(residual * residual)) / total if total > 0 else None,
            "count": len(rows), "first_measurement_t": int(rows[:, 0].min()),
            "last_measurement_t": int(rows[:, 0].max()),
            "measured_flow_min_m3s": float(rows[:, 1].min()),
            "measured_flow_max_m3s": float(rows[:, 1].max())}


def _check_database_rows(data, stations):
    """The artifact's recent sections must equal the frozen SQLite contents."""
    for name, relative in (("bear", "bear/observations.sqlite"), ("american", "observations.sqlite")):
        path = data / relative
        with sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
            rows = db.execute("SELECT t,flow,area FROM channel_measurements WHERE source='usgs' AND site=? "
                              "AND t>=? AND t<? ORDER BY t", (STATIONS[name], RECENT_SINCE, CUTOFF)).fetchall()
        if rows != [tuple(row) for row in stations[name]["measurements"]]:
            raise ValueError(f"{name} artifact does not match the frozen channel measurements")


def load_plan(path, data, baselines):
    """Build cases using only a hashed plan, sections and pre-origin flow means.

    ``baselines`` must contain exactly the three quality-filtered 72-hour means
    named in BASELINE_NAMES. Future target series are intentionally absent.
    """
    path, data = Path(path), Path(data)
    with path.open("rb") as stream:
        plan = tomllib.load(stream)
    if (plan.get("schema") != 1 or plan.get("experiment") != "release-20260408-tributary-transit-sensitivity"
            or plan.get("origin") != ORIGIN or plan.get("geometry_cutoff") != CUTOFF
            or plan.get("recent_measurement_since") != RECENT_SINCE
            or plan.get("fit_method") != "log-linear-area-power-law"
            or plan.get("wave_to_water_speed") != 1.5 or plan.get("baseline_window_hours") != 72
            or plan.get("geography_is_post_event") is not True
            or plan.get("measurements_file") != "tributary_measurements.json"):
        raise ValueError("unsupported or changed preregistered transit plan")
    if set(baselines) != BASELINE_NAMES:
        raise ValueError("baseline composition must be FSB (already containing Yuba), Bear and American only")
    means = {name: _positive(value, name) for name, value in baselines.items()}
    lengths = plan.get("length_m", {})
    if set(lengths) != SEGMENTS:
        raise ValueError("exactly the four declared transit segments are required")
    lengths = {name: _positive(value, name) for name, value in lengths.items()}
    if set(plan.get("cases", {})) != set(CASES):
        raise ValueError("all four preregistered transit cases are required")
    for name, factor in CASES.items():
        if plan["cases"][name].get("speed_factor") != factor or not plan["cases"][name].get("role"):
            raise ValueError("changed or undeclared speed sensitivity")
    geography = plan.get("geometry_sha256", {})
    if set(geography) != {"river", "feather", "bear", "american"} or geography["river"] != _hash(data / "river_geometry.json"):
        raise ValueError("transit geography does not match the frozen river")
    artifact = data / "tributary_measurements.json"
    if _hash(artifact) != plan.get("measurements_sha256"):
        raise ValueError("tributary measurement artifact hash mismatch")
    evidence = json.loads(artifact.read_text(encoding="utf-8"))
    if (evidence.get("schema") != 1 or evidence.get("columns") != ["t", "flow_m3s", "area_m2"]
            or evidence.get("measurement_cutoff") != CUTOFF or evidence.get("recent_measurement_since") != RECENT_SINCE
            or set(evidence.get("stations", {})) != set(STATIONS)):
        raise ValueError("unsupported measurement evidence")
    stations = evidence["stations"]
    fits = {name: fit_area(_rows(station, name)) for name, station in stations.items()}
    _check_database_rows(data, stations)
    mapping = {"feather_fsb_to_bear": ("gridley_historical", means["feather_below_yuba"]),
               "bear_gauge_to_feather": ("bear", means["bear"]),
               "feather_bear_to_sacramento": ("gridley_historical", means["feather_below_yuba"] + means["bear"]),
               "american_gauge_to_sacramento": ("american", means["american"])}
    segments = {}
    for name, (station, q) in mapping.items():
        fit = fits[station]
        area = fit["area_a"] * q ** fit["area_b"]
        speed = _positive(1.5 * q / area, "hydraulic wave speed")
        segments[name] = {"length_m": lengths[name], "section_basis": station,
                          "baseline_flow_m3s": q, "fitted_area_m2": area,
                          "water_speed_m_s": q / area, "central_wave_speed_m_s": speed,
                          "central_lag_s": lengths[name] / speed,
                          "baseline_flow_outside_measurement_range": not fit["measured_flow_min_m3s"] <= q <= fit["measured_flow_max_m3s"],
                          "section_is_local_contemporary_geometry": False}
    cases = {}
    for name, factor in CASES.items():
        delays = {segment: value["central_lag_s"] / factor if factor else 0.0 for segment, value in segments.items()}
        cases[name] = {"speed_factor": factor, "role": plan["cases"][name]["role"],
                       "segment_lag_s": delays,
                       "source_lag_s": {"feather_below_yuba": delays["feather_fsb_to_bear"] + delays["feather_bear_to_sacramento"],
                                        "bear": delays["bear_gauge_to_feather"] + delays["feather_bear_to_sacramento"],
                                        "american": delays["american_gauge_to_sacramento"]}}
    return {"cases": cases, "segments": segments, "fits": fits,
            "pre_origin_baselines_m3s": means,
            "composition": {"feather_mouth": ["FSB through upper and lower Feather", "Bear through Bear and lower Feather"],
                            "excluded_already_in_FSB": ["Yuba", "Oroville", "Thermalito"]},
            "provenance": {"plan_sha256": _hash(path), "measurements_sha256": _hash(artifact),
                           "geometry_sha256": geography, "measurement_sources": {name: station["provenance"] for name, station in stations.items()},
                           "origin": ORIGIN, "geometry_cutoff": CUTOFF, "recent_measurement_since": RECENT_SINCE,
                           "lower_feather_no_local_sections": evidence.get("lower_feather_no_local_sections"),
                           "fit_method": plan["fit_method"]},
            "assumptions": ["Historical upstream Gridley 1987–1998 geometry is transferred over 34.220 km of lower Feather; no contemporary lower-Feather section is established.",
                            "Bear and American each transfer one gauging station's pre-event section relation along an entire reach; local downstream storage and backwater are unresolved.",
                            "The declared 1.5-times-water-speed law and 0.5/1/2 multipliers are hydraulic-wave timing sensitivities, not calibrated travel times or probabilistic forecasts.",
                            "Translation preserves the full hydrograph but supplies no attenuation, floodplain storage or solute dispersion; discharge-wave celerity is not contaminant velocity.",
                            "Upper Sacramento tributary gauge-to-mouth transit remains unresolved and zero in every comparison case.",
                            "The same-clock water ledger remains separate from lag-shifted routing diagnostics.",
                            "Static geography is post-event November 2026; measurements were retrieved later and their historical revision/availability clocks are unknown."]}


def translated_hydrograph(times, values, lag_s):
    """Translate the complete piecewise-linear curve without resampling it."""
    times, values = np.asarray(times, dtype=float), np.asarray(values, dtype=float)
    if (times.ndim != 1 or values.shape != times.shape or len(times) < 2 or not np.isfinite(times).all()
            or not np.isfinite(values).all() or (np.diff(times) <= 0).any()
            or not np.isfinite(lag_s) or lag_s < 0):
        raise ValueError("finite ordered hydrograph and nonnegative lag required")
    return times + lag_s, values.copy()


def route_feather(fsb_times, fsb_values, bear_times, bear_values, targets, case,
                  *, fsb_max_gap_s, bear_max_gap_s):
    """Compose branches at their confluence without intermediate resampling.

    The lower-Feather lag acts on both branches. This avoids adding Bear at
    FSB or adding Yuba twice. Missing support in either contribution remains
    missing in the sum; no zero-filling or unbounded interpolation is allowed.
    """
    segment = case["segment_lag_s"]
    if set(segment) != SEGMENTS or any(not np.isfinite(v) or v < 0 for v in segment.values()):
        raise ValueError("all four nonnegative segment delays are required")
    fsb_lag = segment["feather_fsb_to_bear"] + segment["feather_bear_to_sacramento"]
    bear_lag = segment["bear_gauge_to_feather"] + segment["feather_bear_to_sacramento"]
    return (delayed(fsb_times, fsb_values, targets, fsb_lag, fsb_max_gap_s)
            + delayed(bear_times, bear_values, targets, bear_lag, bear_max_gap_s))
