"""Compare persistence, median, interpolation and two periodic harmonics."""

import numpy as np
from rr_data import mean

HOURS = np.arange(24)
PHASE = 2 * np.pi * HOURS / 24
DESIGN = np.stack(
    [np.ones(24), np.cos(PHASE), np.sin(PHASE), np.cos(2 * PHASE), np.sin(2 * PHASE)],
    axis=1,
)


def project(x, level):
    raw = x["cycle"][:, -1].copy()
    valid = x["valid"]
    assert np.isfinite(raw[valid]).sum(1).min() >= 18
    prior = x["cycle"][:, -7:-1]
    choices = ("flat", "median", "recent", "harmonic", "linear")
    shapes = {k: np.zeros_like(raw) for k in choices}
    completed = {k: raw.copy() for k in choices}
    initial = mean(raw)
    partial = ~np.isfinite(raw).all(1) & valid
    usable = np.isfinite(prior).all(2)
    for i in np.flatnonzero(valid):
        if not partial[i]:
            for k in choices:
                shapes[k][i] = raw[i] - initial[i]
            continue
        known = np.isfinite(raw[i])
        lost = ~known
        coeff, _, rank, _ = np.linalg.lstsq(DESIGN[known], raw[i, known], rcond=None)
        assert rank == 5
        completed["harmonic"][i, lost] = DESIGN[lost] @ coeff
        completed["linear"][i, lost] = np.interp(
            HOURS[lost], HOURS[known], raw[i, known], period=24
        )
        for k in ("linear", "harmonic"):
            shapes[k][i] = completed[k][i] - completed[k][i].mean()
        days = prior[i, usable[i]]
        if len(days):
            cycle = days - days.mean(1, keepdims=True)
            typical = np.median(cycle, axis=0)
            shapes["median"][i] = typical - typical.mean()
            shapes["recent"][i] = cycle[-1]
        for k in ("flat", "median", "recent"):
            pattern = shapes[k][i]
            value = np.mean(raw[i, known] - pattern[known])
            completed[k][i, lost] = value + pattern[lost]
    predictions = {}
    for k, shape in shapes.items():
        known = np.isfinite(raw)
        np.testing.assert_array_equal(completed[k][known], raw[known])
        np.testing.assert_array_equal(np.isfinite(completed[k][valid]), True)
        estimate = level[:, :, None] + shape[:, None, :]
        np.testing.assert_allclose(estimate.mean(-1), level, atol=1e-10, rtol=0)
        predictions[k] = estimate
        if k in ("median", "linear", "harmonic"):
            new = completed[k].mean(1)
            predictions[k + "_level"] = estimate + (new - initial)[:, None, None]
    for v in predictions.values():
        np.testing.assert_allclose(
            v[~partial], predictions["flat"][~partial], atol=1e-10, rtol=0
        )
    return predictions, completed, partial, usable.sum(1)
