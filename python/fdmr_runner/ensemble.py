"""Matched verification and coherent time support for finite river ensembles."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from fdmr_store import Value

from . import ledger

if TYPE_CHECKING:
    from fdmr_plugins.river_routing.channel import ChannelShape

HOUR = 3600
DAY = 24 * HOUR


@dataclass(frozen=True)
class Series:
    issue: int
    available_at: int
    members: tuple[int, ...]
    values: Mapping[int, Sequence[float | None]]


@dataclass(frozen=True)
class RiverGauge:
    chainage: float
    shape: ChannelShape
    observations: Sequence[Value]
    forecast: Series | None


def _common(series: Sequence[Series]) -> tuple[int, tuple[int, ...]]:
    if not series:
        raise ValueError("at least one ensemble is required")
    first = series[0]
    if any(s.issue != first.issue or s.available_at < s.issue for s in series):
        raise ValueError("ensemble issue or availability differs from the expected issue")
    if not first.members or len(set(first.members)) != len(first.members) or any(s.members != first.members for s in series):
        raise ValueError("ensemble member rosters must be identical, ordered and unique")
    return first.issue, first.members


def _complete(row: Sequence[float | None], members: Sequence[int]) -> bool:
    return len(row) == len(members) and all(v is not None and math.isfinite(v) for v in row)


def coherent_targets(series: Sequence[Series], end: int) -> tuple[int, ...]:
    """Contiguous hourly support for every member at every required gauge."""
    issue, members = _common(series)
    result = []
    for t in range(issue, end + 1, HOUR):
        if not all(_complete(s.values.get(t, ()), members) for s in series):
            break
        result.append(t)
    return tuple(result)


def route_river(length: float, gauges: Sequence[RiverGauge], probes: Mapping[str, float], end: int,
                *, anchored: bool = False, warmup: int = 5 * DAY, step: int = 900) -> dict[str, Series]:
    """Route whole trace trajectories through the normal river flow equations.

    The common archive horizon bounds the solve. Each output element loses
    any final hours at which its downstream time shift would exceed that
    horizon. Gauges lacking forecasts explicitly hold their last known flow.
    """
    from fdmr_plugins.river_routing import model

    from . import forecast

    inputs = [g.forecast for g in gauges if g.forecast is not None]
    issue, members = _common(inputs)
    targets = coherent_targets(inputs, end)
    if len(targets) < 2:
        raise ValueError("no contiguous future ensemble forcing at all required gauges")
    if step <= 0 or HOUR % step or warmup < 0 or warmup % step:
        raise ValueError("routing step must divide an hour and fit the warmup")
    if length <= 0 or any(not 0 <= x <= length for x in probes.values()):
        raise ValueError("routing probes must lie within the reach")
    ordered = sorted(gauges, key=lambda g: g.chainage)
    t0 = issue - warmup
    i_origin = warmup // step
    n = (targets[-1] - t0) // step + 1
    known = []
    for gauge in ordered:
        observations = sorted((v.t, v.value) for v in gauge.observations
                              if t0 <= v.t <= issue and v.value is not None and math.isfinite(v.value))
        if not observations or issue - observations[-1][0] > 6 * HOUR:
            raise ValueError(f"no recent pre-origin reading at {gauge.chainage:g} m")
        measured = forecast.on_grid(observations, t0, step, i_origin + 1, max_gap_s=2 * HOUR)
        # The initialization value also covers off-grid readings through issue.
        measured[i_origin] = observations[-1][1]
        known.append(measured)

    elements = model.elements_for(length)
    probe_indices = {
        name: next((i for i, e in enumerate(elements) if e.start <= x < e.end), len(elements) - 1)
        for name, x in probes.items()
    }
    out = {name: defaultdict(list) for name in probes}
    factors = [1.0] * max(1, len(ordered) - 1)
    for index, _ in enumerate(members):
        records = []
        for gauge, measured in zip(ordered, known):
            if gauge.forecast is None:
                flow, _ = forecast.extend(measured, None, i_origin, n, 0)
            else:
                samples = [(t, gauge.forecast.values[t][index]) for t in targets]
                grid = forecast.on_grid(samples, t0, step, n, max_gap_s=HOUR)
                if anchored:
                    flow, _ = forecast.extend(measured, grid, i_origin, n, DAY // step)
                else:
                    flow = measured + grid[i_origin + 1 :]
            records.append(model.GaugeRecord(gauge.chainage, gauge.shape, flow))
        field = model.build(length, records, t0, step)
        # The normal model holds shifted samples past its array bounds.
        # Restrict verification to samples with in-range forcing instead.
        place, travel, segment_total, _ = model._waves(
            elements, records, [model.filled(g.flow) for g in records], factors, factors
        )
        for name, e in probe_indices.items():
            k, downstream_weight, _ = place[e]
            last = targets[-1] - (segment_total[k] - travel[e] if downstream_weight else 0)
            for t in targets[1:]:
                if t > last:
                    break
                out[name][t].append(field.flow[(t - t0) // step][e])
        del field
    available_at = max(s.available_at for s in inputs)
    return {
        name: Series(issue, available_at, members, {t: tuple(x) for t, x in data.items() if _complete(x, members)})
        for name, data in out.items()
    }


def weather_manifest(members: tuple[int, ...], weather: dict) -> dict:
    """Require a fixed weather condition or explicit provider member linkage."""
    if not weather.get("reference"):
        raise ValueError("weather provenance requires a reference")
    mode = weather.get("mode")
    links = weather.get("member_links", {})
    if mode == "deterministic":
        if links:
            raise ValueError("deterministic weather cannot carry a member mapping")
        return {**weather, "meaning": "all river members share one documented weather condition"}
    if mode != "joint" or not weather.get("linkage_reference"):
        raise ValueError("joint river and weather members require documented provider linkage")
    if set(links) != set(members) or len(set(links.values())) != len(members) or not all(links.values()):
        raise ValueError("joint weather linkage must identify exactly one distinct weather member per river member")
    return {**weather, "meaning": "explicit weather member linkage supplied with provenance"}


def scores(member_values: Sequence[float], observed: float, thresholds: Sequence[float]) -> dict:
    """Empirical CRPS, central 80 percent interval, and threshold Brier scores."""
    x = np.sort(np.asarray(member_values, dtype=float))
    n = len(x)
    if n == 0 or not np.isfinite(x).all() or not math.isfinite(observed):
        raise ValueError("verification requires finite ensemble members and observation")
    lo, hi = np.quantile(x, [0.1, 0.9])
    spread = np.dot(2 * np.arange(n) + 1 - n, x) / n ** 2
    return {
        "crps": float(np.abs(x - observed).mean() - spread),
        "interval_80_hit": int(lo <= observed <= hi),
        "interval_80_width": float(hi - lo),
        "brier": {t: float(((x >= t).mean() - (observed >= t)) ** 2) for t in thresholds},
    }


def _summary(rows: list[dict], models: Sequence[str], issue: int, available_at: int,
             members: tuple[int, ...], thresholds: tuple[float, ...]) -> dict:
    if not rows:
        return {"support": {"pairs": 0, "members": len(members)}, "metrics": {}}
    observed = {r["observed_at"] for r in rows}
    endpoints = [rows[0]["target"], rows[-1]["target"]]
    n = len(rows)
    metrics = {}
    for name in models:
        ms = [r["scores"][name] for r in rows]
        metrics[name] = {
            "crps": math.fsum(r["crps"] for r in ms) / n,
            "interval_80_coverage": math.fsum(r["interval_80_hit"] for r in ms) / n,
            "interval_80_width": math.fsum(r["interval_80_width"] for r in ms) / n,
            "brier": {t: math.fsum(r["brier"][t] for r in ms) / n for t in thresholds},
        }
    return {
        "support": {"pairs": n, "observations": len(observed), "members": len(members),
                    "targets": endpoints, "target_days": len({r["target"] // DAY for r in rows}),
                    "nominal_lead_hours": [(t - issue) / HOUR for t in endpoints],
                    "elapsed_lead_hours": [(t - available_at) / HOUR for t in endpoints]},
        "threshold_events": {t: sum(r["observation"] >= t for r in rows) for t in thresholds},
        "metrics": metrics,
    }


def matched_scores(forecasts: Mapping[str, Series], observations: Iterable[Value],
                   end: int, thresholds: Sequence[float]) -> dict:
    """Verify each ensemble and persistence on the same issue, target and observation."""
    series = list(forecasts.values())
    issue, members = _common(series)
    if "persistence" in forecasts:
        raise ValueError("persistence is derived from the pre-origin observations")
    if not all(math.isfinite(t) for t in thresholds):
        raise ValueError("verification thresholds must be finite")
    thresholds = tuple(sorted(set(thresholds)))
    available_at = max(s.available_at for s in series)
    values = sorted((v.t, v.value) for v in observations if v.t <= end and v.value is not None and math.isfinite(v.value))
    mt = np.array([t for t, _ in values], dtype=np.int64)
    mv = np.array([v for _, v in values])
    persist = ledger._persistence(mt, mv, issue)
    targets = sorted(set.union(*(set(s.values) for s in series)))
    excluded = Counter()
    days = defaultdict(list)
    rows = []
    for t in targets:
        if t > end:
            continue
        if t <= available_at:
            excluded["target_at_or_before_availability"] += 1
            continue
        i = ledger._nearest(mt, t)
        if i is None:
            excluded["missing_observation"] += 1
            continue
        if mt[i] <= available_at:
            excluded["observation_at_or_before_availability"] += 1
            continue
        if not all(t in s.values for s in series):
            excluded["missing_forecast"] += 1
            continue
        if not all(_complete(s.values[t], members) for s in series):
            excluded["incomplete_members"] += 1
            continue
        obs = float(mv[i])
        available = {name: s.values[t] for name, s in forecasts.items()}
        if persist is not None:
            available["persistence"] = [persist]
        row = {"target": t, "observed_at": int(mt[i]), "observation": obs,
               "lead_hours": (t - issue) / HOUR,
               "scores": {name: scores(x, obs, thresholds) for name, x in available.items()}}
        rows.append(row)
        days[(t - issue - 1) // DAY + 1].append(row)
    models = [*forecasts, "persistence"] if persist is not None else list(forecasts)
    return {
        "issue": issue, "available_at": available_at, "observation_match_seconds": ledger.MATCH_S,
        "status": "matched" if rows else "no_shared_outcomes",
        "persistence_status": "matched" if rows and persist is not None else "no_recent_observation" if persist is None else "no_shared_outcomes",
        "member_ids": members, "threshold_units": "m3/s", "threshold_operator": ">=",
        **_summary(rows, models, issue, available_at, members, thresholds),
        "by_lead_day": [
            {"lead_day": d, **_summary(rs, models, issue, available_at, members, thresholds)}
            for d, rs in sorted(days.items())
        ],
        "matched_targets": [{"target": r["target"], "observed_at": r["observed_at"],
                             "nominal_lead_hours": r["lead_hours"], "members": len(members)} for r in rows],
        "exclusions": dict(excluded),
    }
