"""Protect the launch level against a moving front, fluctuating supply or tidal overlap."""

import numpy as np

NAMES = ("passage", "spread", "overlap")


def decrease(shift, noise):
    return np.sign(shift) * np.maximum(abs(shift) - noise, 0.0)


def front(shift, observed, modeled):
    if not (shift * observed < 0 and observed * modeled > 0):
        return shift
    return decrease(shift, min(abs(observed), abs(modeled)))


def coincidence(y, x):
    a, b = np.quantile(y, [0.1, 0.9])
    c, d = np.quantile(x, [0.1, 0.9])
    extent = max(b, d) - min(a, c)
    return max(0.0, min(b, d) - max(a, c)) / extent if extent > 0 else 1.0


def apply(train, raw, uniform, valid):
    out = {k: uniform.copy() for k in NAMES}
    for j in np.flatnonzero(valid):
        y = train[-100:, j]
        ok = np.isfinite(y) & (y >= 0)
        x = raw[:100, j][ok]
        out["overlap"][j] *= 1.0 - coincidence(y[ok], x)
        past = train[-600:, j].reshape(6, 100)
        ok = np.isfinite(past) & (past >= 0.0)
        count = ok.sum(axis=1)
        levels = np.where(
            count >= 75, np.where(ok, past, 0.0).sum(1) / np.maximum(count, 1), np.nan
        )
        diff = np.diff(levels)
        if np.isfinite(diff[-1]):
            out["passage"][j] = front(
                uniform[j], diff[-1], raw[100:200, j].mean() - raw[:100, j].mean()
            )
        if np.isfinite(diff).sum() >= 3:
            out["spread"][j] = decrease(uniform[j], np.nanmedian(abs(diff)))
    summary = {}
    for name, delta in out.items():
        assert (abs(delta) <= abs(uniform) + 1.0e-7).all() and (
            delta * uniform >= 0
        ).all()
        summary[name] = {
            "reduced": int((abs(uniform - delta) > 1.0e-6).sum()),
            "mean_reduction": float(np.mean(abs(uniform - delta))),
            "changes": [round(v, 5) for v in delta - uniform],
        }
    return {
        name: np.broadcast_to(delta, raw.shape) for name, delta in out.items()
    }, summary
