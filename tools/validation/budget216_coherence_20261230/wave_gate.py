"""Portable oscillation criteria independent of site, provider or future observations."""

from __future__ import annotations

import numpy as np
from phase_projection import LAGS, before

METHODS = {"tide": "repeat", "recurring": "energetic", "selective": "clock_choice"}


def coefficient(left, right):
    total = np.sum(left * left, axis=1) + np.sum(right * right, axis=1)
    return np.divide(
        2 * np.sum(left * right, axis=1),
        total,
        out=np.zeros(len(left)),
        where=total > 0,
    )


def detect(samples):
    """Rows of current, one and two earlier lunar cycles, then two daily controls."""
    if samples.ndim != 3 or samples.shape[1:] != (5, 9):
        raise ValueError("Expected five tracks with nine samples")
    dif = samples[:, :, :-1] - samples[:, :, 1:]
    common = np.isfinite(dif).all(axis=1)
    n = common.sum(axis=1)
    valid = n >= 6
    dif = np.where(common[:, None, :], dif, 0.0)
    x = dif[:, 0]
    agreement = np.stack([coefficient(x, dif[:, i]) for i in range(1, 5)], axis=1)
    tide = valid & (agreement[:, 0] > 0.5) & (agreement[:, 1] > 0.5)
    rms = np.sqrt(np.sum(x * x, axis=1) / np.maximum(1, n))
    base = np.where(common, abs(samples[:, 0, :-1]), 0.0).sum(axis=1) / np.maximum(1, n)
    oscillation = (
        (np.min(x, axis=1) < 0)
        & (np.max(x, axis=1) > 0)
        & (rms > 0.1 * base)
        & (rms >= 0.25)
    )
    energetic = tide & oscillation
    winning = agreement[:, :2].sum(axis=1) > agreement[:, 2:].sum(axis=1)
    return {
        "valid": valid,
        "repeat": tide,
        "energetic": energetic,
        "clock_choice": energetic & winning,
    }


def prior_gates(p, z):
    offsets = (
        np.array([0, *LAGS[:2], 96, 192])[:, None] + 4 + 12 * np.arange(9)[None, :]
    )
    index = z.index[:, None, None] - offsets[None, :, :]
    obs = before(p, z.available, index, z.receipt[:, None, None])
    return detect(obs)
