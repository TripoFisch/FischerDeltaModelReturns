"""Initialize conductivity once on connected stretches before forecast transport.

A station constrains the starting inventory, never the subsequent fluxes.
The comparison uses the modeled channel mean, as does the forecast ledger.
Each hour contributes one mean difference even where meters sample faster.
"""
from __future__ import annotations

import math

import numpy as np

from .assimilate import along_channels

HOUR = 3600
WINDOW = 25 * HOUR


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
        report = innovation(times, history[:, anchor], readings.get(site, []))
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
