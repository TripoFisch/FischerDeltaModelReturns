"""CNRFC comparisons and shared-input postprocessing only."""

import numpy as np

from gauges_rain import DELTA_INDEX


def native_daily(values):
    return values[20:].reshape(14, 24, 4, -1).mean(1)


def corrections(values, last):
    measured = last[DELTA_INDEX]
    delta = measured - values[0].mean(1)
    span = np.arange(len(values))[:, None, None]
    anchored = values + delta[None, :, None] * np.maximum(1 - span / 24, 0)
    gradual = values + delta[None, :, None] * np.exp(-span / 72)
    # Keep high-frequency runoff departures intact. Reduce only the slowest fifth.
    base = np.quantile(values, 0.2, axis=0)
    limited = np.maximum(-base, delta[:, None])
    base_only = np.maximum(
        values
        + np.minimum(values / np.maximum(base, 0.1), 1)
        * limited[None, :, :]
        * np.exp(-span / 96),
        0,
    )
    # Cap the short-lived log ratio, taper it over a storm transit.
    start = np.maximum(values[0].mean(1), 0.1)
    scale = np.clip(np.log(np.maximum(measured, 0.1) / start), -np.log(2), np.log(2))
    adjusted = values + np.maximum(values - base, 0) * np.expm1(
        scale[None, :, None] * np.exp(-span / 48)
    )
    return {
        k: native_daily(np.maximum(v, 0))
        for k, v in [
            ("anchor", anchored),
            ("gradual", gradual),
            ("base", base_only),
            ("ratio", adjusted),
        ]
    }


def uncertainty(raw, anchored, last, grid):
    low, high = np.quantile(raw, [0.1, 0.9], axis=2)
    la, ha = np.quantile(anchored, [0.1, 0.9], axis=2)
    p = last[DELTA_INDEX]
    # The launch reading is about one day before the first valid mean starts.
    # Establish a hydrology floor from historical swings at the corresponding lag.
    histories = grid[:, DELTA_INDEX]
    diff = []
    for h in range(2, 16):
        a = np.log(histories[h:] + 0.1) - np.log(histories[:-h] + 0.1)
        diff.append(np.quantile(a, [0.1, 0.9], axis=0))
    floor = np.stack(diff, axis=1)
    previous = (p + 0.1) * np.exp(floor) - 0.1
    step = np.quantile(np.diff(np.log(histories + 0.1), axis=0), [0.1, 0.9], axis=0)
    one = (p + 0.1) * np.exp(step) - 0.1
    return {
        "native": (low, high),
        "anchor": (la, ha),
        "envelope": (np.minimum(low, la), np.maximum(high, ha)),
        "hold": (np.minimum(low, p), np.maximum(high, p)),
        "floor1": (np.maximum(0, np.minimum(low, one[0])), np.maximum(high, one[1])),
        "floor": (
            np.maximum(0, np.minimum(low, previous[0])),
            np.maximum(high, previous[1]),
        ),
    }
