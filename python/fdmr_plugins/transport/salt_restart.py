"""Initialize conductivity once on connected stretches before forecast transport.

Only a configured held river source can change subsequent input water quality.
The comparison uses the modeled channel mean, as does the forecast ledger.
Each hour contributes one mean difference even where meters sample faster.
"""
from __future__ import annotations

import math

import numpy as np

from .assimilate import along_channels

HOUR = 3600
WINDOW = 25 * HOUR


def lag_seconds(station):
    """Shift a whole tidal day back for a slow reach with delayed telemetry."""
    hours = station.get("lag_hours", 0)
    if type(hours) is not int or not 0 <= hours * HOUR <= WINDOW:
        raise ValueError("conductivity lag must be whole hours within one tidal day")
    return hours * HOUR


def innovation(times, modeled, readings):
    """Conductivity difference over a preceding tidal day, or a reason to skip."""
    end = times[-1]
    hours: dict[int, list] = {}
    for t, value in readings:
        if times[0] <= t <= end and end - t < WINDOW and np.isfinite(value) and value > 0:
            hours.setdefault(int((end - t) // HOUR), []).append((t, value))
    report = {"hours": len(hours)}
    if len(hours) < 18 or min(hours) >= 4 or max(hours) < 20:
        return {**report, "skipped": "insufficient or stale readings"}
    samples = []
    for hour in sorted(hours):
        t, v = np.array(hours[hour]).T
        samples.append((v.mean(), np.interp(t, times, modeled).mean()))
    actual, predicted = (float(v) for v in np.mean(samples, axis=0))
    if not (math.isfinite(predicted) and predicted > 100 and actual > 100 and 1/3 <= actual/predicted <= 3):
        return {**report, "skipped": "outside conductivity checks"}
    return {**report, "observed": actual, "model": predicted, "difference": actual - predicted}


def held_source(clock, issue, concentrations, stations, readings):
    """Supply a proxy only for a persistently flat, precomputed river input.

    This runs before transport allocates its source arrays. Only post-issue
    inflow is changed. The station is configured on the connected head
    reach. A changing forecast or an incomplete tidal day has priority.
    """
    result = dict(concentrations)
    logs = {}
    for station in stations:
        source = station.get("held_inflow")
        if not source:
            continue
        site = station["site"]
        if source in logs or lag_seconds(station) or station.get("confirm"):
            raise ValueError("held inflow needs one unlagged conductivity gauge")
        values = concentrations[source]
        log = logs[source] = {"site": site}
        start = int(np.searchsorted(clock, clock[issue]-WINDOW))
        if (clock[issue] - clock[start] != WINDOW or issue+1 >= len(clock)
                or not np.all(values[start:] == values[issue])):
            log["skipped"] = "no sustained hold"
            continue
        window = slice(start, issue+1)
        report = innovation(clock[window], values[window], readings.get(site, []))
        log.update(report)
        if "observed" in report:
            result[source] = values.copy()
            result[source][issue+1:] = report["observed"]
    return result, logs


def _weights(net, indices, anchor, length):
    """Limit the analysis to the declared connected channels.

    The initial update stops at the confluences. Water and salt may still
    pass them in either direction throughout the actual forecast.
    """
    from . import Network

    sub = Network(net.nodes, net.up[indices], net.down[indices], net.length[indices],
                  net.dispersion[indices], 0, [], [], net.cell_length)
    d = along_channels(sub, [(indices.index(anchor), float(net.length[anchor])/2)])["cells"][0]
    if not np.isfinite(d).all() or length < 0 or not math.isfinite(length):
        raise ValueError("invalid or disconnected conductivity stretch")
    cells = np.concatenate([np.arange(net.first[j], net.last[j]+1) for j in indices])
    if len(cells) != len(d):
        raise ValueError("conductivity restart and transport cells differ")
    # A compact marsh branch gets one common offset. Longer river reaches
    # lose correlation with distance along the water.
    return cells, (np.exp(-d / length) if length else np.ones_like(d))


def _stretch_report(grid, times, history, station, readings):
    """Keep only the discrepancy supported by every meter on the reach."""
    lag = lag_seconds(station)
    end = int(times[-1]) - lag
    stop = int(np.searchsorted(times, end, side="right"))
    if lag and (not stop or times[stop-1] != end or times[0] > end - WINDOW):
        return {"hours": 0, "window_end": end, "skipped": "incomplete model history"}

    def paired(meter):
        j = grid.channel_ids.index(meter["channel"])
        return innovation(times[:stop], history[:stop, j], readings.get(meter["site"], []))

    report = paired(station)
    if lag:
        report["window_end"] = end
    others = station.get("confirm", [])
    if not others:
        return report
    seen = {station["site"]}
    checks = report["confirm"] = []
    for meter in others:
        if meter["site"] in seen or meter["channel"] not in station["channels"]:
            raise ValueError("repeated or mislocated conductivity confirmation")
        seen.add(meter["site"])
        checks.append({"site": meter["site"], "channel": meter["channel"], **paired(meter)})
    if "difference" not in report:
        return report
    # Never extend a tidal error of one sign into water with the opposite
    # error. A missing confirmation also leaves this entire reach alone.
    own = report.pop("difference")
    report["local_difference"] = own
    if any("difference" not in c for c in checks):
        report["skipped"] = "incomplete conductivity confirmation"
    elif any(c["difference"] * own <= 0 for c in checks):
        report["skipped"] = "conductivity differences disagree"
    else:
        report["difference"] = min([own, *(c["difference"] for c in checks)], key=abs)
    return report


def initialize(grid, tr, times, history, stations, readings, *, split=None):
    """Apply the increment to wet channel cells and book EC times volume."""
    required = set(split["requires"]) if split else set()
    if split and (not required or not required.issubset({s["site"] for s in stations})):
        raise ValueError("junction split requires configured starting gauges")
    occupied = set()
    updates = []
    logs = []
    before = tr.mass()
    for station in stations:
        site = station["site"]
        anchor = grid.channel_ids.index(station["channel"])
        channels = [grid.channel_ids.index(c) for c in station["channels"]]
        if anchor not in channels or len(set(channels)) != len(channels) or occupied.intersection(channels):
            raise ValueError("overlapping or mislocated conductivity stretch")
        occupied.update(channels)
        report = _stretch_report(grid, times, history, station, readings)
        logs.append({"site": site, "channel": station["channel"], **report})
        if "difference" not in report:
            continue
        cells, weights = _weights(grid.net, channels, anchor, station["length_m"])
        original = tr.c[cells]
        if not np.isfinite(original).all() or np.any(original < 0):
            raise ValueError("invalid conductivity before initialization")
        # Bound each wet cell separately as well as checking the gauge.
        raw = 0.9 * report["difference"] * weights
        inc = np.where(tr.v[cells] > 0, np.clip(raw, -2*original/3, 2*original), 0.)
        logs[-1].update(added=float(inc @ tr.v[cells]), limited=int(np.sum(inc != raw)))
        updates.append((cells, inc, logs[-1]))
    # The split and its two starting corrections were tested together.
    # Keep the independent marsh update even if either river gauge fails.
    if split and required.issubset({entry["site"] for _, _, entry in updates}):
        from .split import JunctionSplit
        tr.split = JunctionSplit(grid, split["tributary"], split["preferred"], split["other"])
    for cells, inc, entry in updates:
        if entry["site"] in required and tr.split is None:
            entry.pop("difference")
            entry.pop("added")
            entry.pop("limited")
            entry["skipped"] = "incomplete set of split gauges"
            continue
        tr.c[cells] += inc
    added = tr.mass() - before
    if not math.isclose(added, sum(v.get("added", 0.) for v in logs), abs_tol=1e-11 * max(1., before)):
        raise ValueError("unaccounted conductivity initialization")
    tr.added += added
    return {"issue": int(times[-1]), "gauges": logs, "added": added, "unit": "uS/cm m3"}
