"""Frozen, offline Martinez inlet experiments. Never change the water or an issued product."""
from copy import copy

import numpy as np


def boundary(case, first, hold, arm):
    """Return a private set of sources from the archived as-issued forcing and simulated flow.

    first and hold are 5-minute array indices. Determine hold from the archived
    source metadata, independently of verification readings. For the historical
    tests keep the original source while its transition is still in the future.
    """
    if first < hold:
        return case.sources
    if arm not in ("tide", "trend", "short"):
        raise ValueError("unknown inlet trial")
    grid = case.grid
    channel = grid.channel_ids.index(441)
    node = grid.net.down[channel]
    x = np.asarray(case.sources.boundary[node], float)
    if grid.dt != 300 or hold < 144*12 or not 0 <= first < len(x):
        raise ValueError("incomplete tidal history or unexpected time step")
    if not np.all(x[hold:] == x[hold]):
        raise ValueError("inlet has active forecast forcing")
    flow = np.asarray(case.water.flow[:, channel, 1], float)
    hours = (np.arange(len(x)) - hold) / 12
    train = (hours >= -144) & (hours < 0)
    history = x[train]
    inward = np.maximum(-flow[train], 0.)
    if not np.isfinite(history).all() or np.min(history) <= 0 or not np.isfinite(flow).all():
        raise ValueError("invalid archived history or simulated flow")
    if inward.sum() <= 0 or np.var(history) <= 0:
        return case.sources

    # Instantaneous transport and accumulated tidal displacement. The centred
    # filter uses the simulated water available at issue. No future EC enters it.
    f = flow / 10000.
    tide = np.cumsum(f - np.mean(f[train]))
    delta = tide - np.convolve(np.pad(tide, 150, mode="edge"), np.ones(301)/301, "valid")
    design = np.column_stack([f, delta])
    A = np.column_stack([np.ones(len(x)), design])
    b = np.linalg.lstsq(A[train], history, rcond=None)[0]
    anomaly = design @ b[1:]
    anomaly -= np.average(anomaly[train], weights=inward)
    variance_explained = 1 - np.var(A[train] @ b - history) / np.var(history)
    anomaly *= variance_explained

    if arm in ("trend", "short"):
        # Least-squares slope across three successive 25-hour means.
        daily = [np.mean(x[hold-i*300:hold-(i-1)*300]) for i in range(1, 4)]
        slope = (daily[0] - daily[2])/2
        anomaly += slope * (1 - np.exp(-np.maximum(hours + 12.5, 0.) / 25.))
    if arm == "short":
        lead = (np.arange(len(x)) - first) / 12
        anomaly *= np.exp(-np.maximum(lead, 0.)/25.)
    y = x.copy()
    y[first:] = np.clip(x[hold] + anomaly[first:], np.min(history), np.max(history))
    result = copy(case.sources)
    result.boundary = dict(case.sources.boundary)
    result.boundary[node] = y
    return result
