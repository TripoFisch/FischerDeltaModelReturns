"""Route independent tributary inputs to Bend, without a future downstream gauge."""

import numpy as np
from scipy.optimize import lsq_linear

from gauges_rain import CRE, read


def coefficients(grid):
    meta = read("basins")
    names = ("Cow", "Cottonwood", "Battle")
    area = meta["difference_km2"] / sum(meta["gauges"][s]["km2"] for s in names)
    q = grid[:, CRE].sum(1)
    regulated = grid[:, :2].sum(1)
    surge = np.maximum(q - np.median(q), 0)
    # Estimate transit and excess area on pre-2023 daily water balances.
    predictors = np.stack([q[:-1] - q[1:], surge[1:], np.ones(len(q) - 1)], axis=1)
    response = grid[1:, -1] - regulated[1:] - q[1:]
    fit = lsq_linear(predictors, response, bounds=([0, 0, -np.inf], [1, area, np.inf]))
    assert fit.success
    lag, factor, base = fit.x
    return {
        "lag": lag,
        "area_max": area,
        "storm_factor": factor,
        "residual": base,
        "median": np.median(q),
    }


def junction(tributaries, last, coef, method):
    incoming = tributaries.sum(1)
    initial = last[CRE].sum()
    regulated = last[:2].sum()
    lag = coef["lag"]
    k = coef["storm_factor"]
    decay = np.exp(-np.arange(1, 15) / 2)
    if method == "sum":
        return incoming + regulated
    if method == "blend":
        lag, k = 0.5, 0
    if method == "quiet":
        k = 0
    if method == "max":
        k = coef["area_max"]
    if method == "carry":
        decay = 1
    prior = np.r_[initial, incoming[:-1]]
    channel = lag * prior + (1 - lag) * incoming
    assert np.isclose(channel.sum() + lag * (incoming[-1] - initial), incoming.sum())
    local = coef["residual"] + k * np.maximum(incoming - coef["median"], 0)
    local0 = coef["residual"] + k * max(initial - coef["median"], 0)
    gap = last[-1] - initial - regulated - local0
    result = regulated + channel + local + gap * decay
    return np.maximum(result, 0)


def discharge(tributaries, last, coef, method="fitted"):
    bnd = junction(tributaries, last, coef, method)
    return np.column_stack((tributaries, bnd))
