"""Retrospective error attribution. No routine here can produce a forecast."""

import numpy as np


def partition(observed, predicted):
    """Partition exactly on the measured quarters, retaining short final blocks."""
    ok = np.isfinite(observed)
    assert ok.any() and np.isfinite(predicted[ok]).all()
    error = predicted - observed
    total = float(np.dot(error[ok], error[ok]))
    level, swings = 0.0, 0.0
    errors = []
    n = int(ok.sum())
    for i in range(0, len(error), 100):
        v = error[i : i + 100]
        v = v[np.isfinite(v)]
        if not len(v):
            continue
        level += len(v) * v.mean() ** 2
        swings += np.sum((v - v.mean()) ** 2)
        errors.append((len(v), np.sum(v**2)))
    np.testing.assert_allclose(total, level + swings, rtol=1.0e-10, atol=1.0e-8)
    one = float(max(error[ok] ** 2))
    omitted = [(max(0.0, total - z) / (n - m)) ** 0.5 for m, z in errors if m < n]
    return {
        "n": n,
        "sse": total,
        "background": float(level),
        "swing": float(swings),
        "rmse": (total / n) ** 0.5,
        "max_one": one,
        "drop_one": (max(0.0, total - one) / (n - 1)) ** 0.5 if n > 1 else None,
        "drop_low": min(omitted, default=None),
        "drop_high": max(omitted, default=None),
    }


def timing(observed, predicted):
    """Only the same 84 interior slots enter every shift of a complete block."""
    shifts = np.arange(-8, 9)
    before = after = 0.0
    count = 0
    chosen = []
    for i in range(0, len(observed) - 99, 100):
        y = observed[i + 8 : i + 92]
        ok = np.isfinite(y)
        if ok.sum() < 0.8 * len(y):
            continue
        ids = i + np.arange(8, 92)[ok]
        samples = predicted[ids[None, :] + shifts[:, None]]
        assert np.isfinite(samples).all()
        delta = samples - y[ok][None, :]
        energy = np.sum((delta - delta.mean(1, keepdims=True)) ** 2, axis=1)
        best = min(range(17), key=lambda k: (energy[k], abs(k - 8)))
        before += energy[8]
        after += energy[best]
        chosen.append(15 * (best - 8))
        count += int(ok.sum())
    return {
        "interior": count,
        "centered": float(before),
        "oracle": float(after),
        "blocks": len(chosen),
        "lag_min": float(np.median(chosen)) if chosen else None,
    }
