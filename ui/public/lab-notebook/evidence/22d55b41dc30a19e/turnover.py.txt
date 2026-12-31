"""Test two-water turnover without moving the first 24 hours."""

import numpy as np
from flow_memory import H, hours

TRIALS = ("addition", "excess", "residence", "delay")


def smooth(h, x, tau):
    y = np.zeros_like(x, dtype=float)
    for i in range(1, len(y)):
        weight = -np.expm1(-(h[i] - h[i - 1]) / tau)
        y[i] = y[i - 1] + weight * (x[i] - y[i - 1])
    return y


def excess(base, level, x, scale):
    frac = np.divide(scale, np.abs(x), out=np.ones_like(x, dtype=float), where=x != 0)
    return base + np.clip(1.0 - frac, 0.0, 1.0) * (level + x - base)


def changes(f, targets, pub, t, c, report):
    ref = np.asarray(f["envelope_steady"])
    control = dict.fromkeys(TRIALS, ref)
    if not report or not all(s["lag"] for s in report["sites"]):
        return control
    end = targets[0] - report["age"]
    assert t[-1] <= targets[0] <= pub and np.all(np.diff(targets) > 0)
    levels = {
        i: z.mean()
        for i in range(28)
        if (z := hours(t, c, end - i * 25 * H)) is not None
    }
    assert len(levels) == report["blocks"]
    diff = [abs(v - levels[i - 1]) for i, v in levels.items() if i - 1 in levels]
    if not diff:
        return control
    scale = np.median(diff)
    tau = 25 * min(s["lag"] for s in report["sites"])
    h = (targets - pub) / H
    level = np.asarray(f["level"])
    x = np.asarray(f["agree"]) - level
    gated = excess(ref, level, x, scale)
    weight = np.exp(-np.maximum(0.0, h - 24) / tau)
    mixed = gated + weight * (np.asarray(f["held"]) - gated)
    delayed = excess(ref, level, smooth(h, x, tau), scale)
    trials = {
        "addition": ref + x,
        "excess": gated,
        "residence": mixed,
        "delay": delayed,
    }
    out = {k: np.maximum(v, 0.0) for k, v in trials.items()}
    for v in out.values():
        assert np.isfinite(v).all() and np.array_equal(v[h <= 24], ref[h <= 24])
    return out
