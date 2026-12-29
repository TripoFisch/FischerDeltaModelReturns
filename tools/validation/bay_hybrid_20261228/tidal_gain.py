"""Apply only the share of an observed error supported before issue."""

from unittest.mock import patch
import sys
import numpy as np

import network_trial
from network_memory import supported, common, beyond

SPLITS = {
    "repeat": ((0, 150), (150, 300)),
    "quarterly": ((0, 75), (75, 150), (150, 225), (225, 300)),
    "overlap": ((0, 150), (75, 225), (150, 300)),
}
WEIGHTS = ("exchanged", "resident", "variance", "triangle", "occupation")
ARMS = (
    "repeat",
    "quarterly",
    "overlap",
    *(k + s for k in WEIGHTS for s in ("", "twice")),
)


def windows(measured, model, mode, signal):
    answers = [signal]
    for u, v in SPLITS[mode]:
        # Form hourly means to avoid giving a station extra weight after a reporting change.
        m = np.arange(u + 1, v + 1)
        idx = m[np.isfinite(measured[m]) & (measured[m] > 0)]
        bins = (idx - u - 1) // 12
        unique = np.unique(bins)
        if len(unique) < (v - u) / 24.0:
            return 0.0
        obs = np.mean([measured[idx[bins == i]].mean() for i in unique])
        sim = np.mean([model[idx[bins == i]].mean() for i in unique])
        answers.append(beyond(obs, obs - sim))
    return common(answers)


def extent(x, q, volume, mode, n):
    # Track a parcel in cumulative volume from the upstream boundary. Discard
    # tracks on first exit, even if they would have come back later.
    active = np.zeros(len(volume), dtype=bool)
    z = np.zeros_like(volume)
    for j in range(len(volume) - 1):
        z[j] = x * volume[j]
        active[j] = True
        z[: j + 1] += q[j, 0] * 300.0
        active[: j + 1] &= (z[: j + 1] >= 0.0) & (z[: j + 1] <= volume[j + 1])
    pos = z[:-1] / volume[-1]
    ok = active[:-1]
    if not np.any(ok):
        return np.zeros(n)
    cell = np.minimum(n - 1, np.floor(pos[ok] * n).astype(int))
    if mode == "triangle":
        dist = (np.arange(n) + 0.5) / n - x
        width = np.where(dist < 0, x - pos[ok].min(), pos[ok].max() - x)
        return np.maximum(0.0, 1.0 - abs(dist) / np.maximum(width, 1.0e-12))
    assert mode == "occupation"
    swept = abs(q[ok] @ np.array([1 - x, x])) * 300.0
    return np.minimum(
        1.0, np.bincount(cell, weights=swept, minlength=n) * n / volume[-1]
    )


def proposal(g, t, h, data, observations, flow, v, inc, mode):
    idx, _, _, rows = supported(g, t, h, data, observations, inc)
    y = np.zeros(len(v))
    spread = np.zeros(len(v))
    xx = np.zeros(len(v))
    for k in idx:
        values, noise, position = [], [], []
        for j, (_, loc, x) in enumerate(observations):
            if k != loc or "signal" not in rows[j]:
                continue
            signal = rows[j]["signal"]
            if mode in SPLITS or mode.endswith("twice"):
                gate = mode if mode in SPLITS else "repeat"
                signal = windows(data[:, j], h[:, k] + inc[k], gate, signal)
            rows[j]["used"] = signal
            values.append(signal)
            position.append(x / g.net.length[k])
            noise.append(np.nanvar(data[:, j] - h[:, k]))
        y[k] = common(values)
        spread[k] = max(noise)
        xx[k] = np.mean(position)
    return y, rows, spread, xx


def initialize(cfg, g, water, tr, issue, t, h, obs, values, *, mode):
    assert mode in ARMS and len(obs) == 35 and t[-1] == g.t0 + issue * 300
    ref = tr.c.copy()
    prior = network_trial.research_start.initialize(
        cfg, g, water, tr, issue, t, h, obs, values
    )
    cuts = tr.net.first
    volume = np.add.reduceat(tr.v, cuts)
    current = np.add.reduceat((tr.c - ref) * tr.v, cuts)
    existing = np.divide(current, volume, out=np.zeros_like(volume), where=volume > 0)
    past = water.flow[issue - 299 : issue + 1].astype(float)
    y, rows, noise, xx = proposal(g, t, h, values, obs, past, volume, existing, mode)
    before = tr.mass()
    change = np.zeros_like(tr.c)
    for k in np.flatnonzero(y):
        if volume[k] <= 0:
            continue
        base, n = tr.net.first[k], tr.net.n[k]
        section = slice(base, base + n)
        scale = mode.removesuffix("twice")
        x = xx[k]
        assert 0 <= x <= 1.0
        q = past[:, k]
        residence = np.exp(-sum(abs(q @ np.array([1 - x, x]))) * 300.0 / volume[k])
        if scale in SPLITS:
            factor = 1.0
        elif scale == "variance":
            factor = y[k] ** 2 / (y[k] ** 2 + noise[k])
        elif scale in ("resident", "exchanged"):
            factor = residence if scale == "resident" else 1.0 - residence
        else:
            area = water.volume[issue - 300 : issue + 1, k].astype(float)
            factor = extent(x, q, area, scale, n)
        initial = tr.c[section]
        step = np.clip(y[k] * factor, -2 * initial / 3, 2 * initial)
        change[section] = np.where(tr.v[section] > 0, step, 0.0)
    tr.c += change
    delta = tr.mass() - before
    tr.added += delta
    residual = abs(change @ tr.v - delta) / before
    assert residual < 1.0e-10 and min(tr.c) >= 0
    return dict(
        sites=rows,
        added=delta,
        maximum=float(abs(change).max()),
        active=np.count_nonzero(change),
        ledger=residual,
        fallback=prior["fallback"],
    )


if __name__ == "__main__":
    runner = network_trial.issue_water
    with patch.object(runner, "initialize", initialize):
        for name in sys.argv[2:] or ARMS:
            runner.replay(sys.argv[1], name)
