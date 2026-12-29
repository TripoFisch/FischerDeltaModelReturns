"""Frozen tide and salt-front readouts, separate from transport.

No future observation enters the fit. Predictions use the existing historical
flow run, so these are reconstructed station estimates. They never feed a node.
"""

from pathlib import Path
import json, sys
import numpy as np
from scipy.special import expit, logit
from scipy.ndimage import uniform_filter1d
from past_only import data
from port_source import CASES, baseline, digest

DIR = Path("points")
DIR.mkdir(exist_ok=True)
PERIOD = 24.8412


def harmonics(t):
    a = 2 * np.pi * t / PERIOD
    return np.stack(
        [np.ones_like(t), np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)], axis=1
    )


METHODS = ("lastday", "linear", "fraction", "duration", "exchange", "drift")


def reservoir(x, dt, y0):
    # Two countering relaxation time scales. The longer release is a
    # separate sensitivity to brackish water retained outside the thalweg.
    a = b = y0
    out = np.empty_like(x)
    for j, u in enumerate(x):
        a += (u - a) * (-np.expm1(-dt / (PERIOD / 16)))
        b += (a - b) * (-np.expm1(-dt / (PERIOD / (8 if a > b else 4))))
        out[j] = (a + b) / 2
    return out


def estimate(t, z, h, curve):
    good = np.isfinite(z) & (z >= 0)
    within = (t > -25) & good
    if (
        len(set(np.floor(-t[good] / 1.0).astype(int))) < 126
        or within.sum() < 72
        or t[good][-1] < -3
    ):
        return {}
    y = z[good]
    v = t[good]
    recent = np.mean(z[within])
    X = harmonics(v)
    future = harmonics(h)
    if np.linalg.cond(X) > 1e4:
        return {}

    def project(u):
        return future @ np.linalg.lstsq(X, u, rcond=None)[0]

    low, high = np.quantile(y, [0.025, 0.975])
    spread = max(1.0, high - low)
    lo = max(0.0, low - 0.1 * spread)
    hi = high + 0.1 * spread
    fraction = lo + (hi - lo) * expit(
        project(logit(np.clip((y - lo) / (hi - lo), 0.01, 0.99)))
    )
    linear = np.maximum(0.0, project(y))
    # Match duration below each concentration, using only a launch-week
    # analogue of the model tide, here the reconstructed harmonic at the
    # observation times. No order statistic of verification data is used.
    fit = X @ np.linalg.lstsq(X, y, rcond=None)[0]
    if np.ptp(fit) > 1e-6:
        p = (np.searchsorted(np.sort(fit), linear, side="left") + 0.5) / (len(fit) + 1)
        duration = np.quantile(y, p)
    else:
        duration = linear.copy()
    filtered = reservoir(fraction, 0.25, y[-1])
    moving = uniform_filter1d(curve, size=99, mode="reflect")
    drift = moving - np.mean(moving[:100])
    return dict(
        lastday=np.full_like(h, recent),
        linear=linear,
        fraction=fraction,
        duration=duration,
        exchange=filtered,
        drift=np.maximum(0.0, fraction + drift),
    )


def create(c):
    t, prior, names, targets = data(c)
    clock, curve = baseline(c)
    assert np.array_equal(targets, clock) and t[-1] == clock[0] - 900
    relative = (t[::3] - t[-1]) / 3600
    last = relative > -168
    h = (clock - t[-1]) / 3600
    log = {}
    # An outage in the final 24 h leaves six observed days.
    for scenario, scale, gap in [
        ("usual", 1.0, 0),
        ("outage", 1.0, 24),
        ("low", 0.97, 0),
        ("high", 1.03, 0),
    ]:
        forecasts = {k: curve.copy() for k in METHODS}
        support = []
        for j, name in enumerate(names):
            keep = last & (relative <= -gap)
            pred = estimate(
                relative[keep] + gap, prior[::3, j][keep] * scale, h + gap, curve[:, j]
            )
            if not pred:
                continue
            support.append(j)
            for k, x in pred.items():
                forecasts[k][:, j] = x
        assert all(np.isfinite(a).all() and a.min() >= 0 for a in forecasts.values())
        file = DIR / f"{c}-{scenario}.npz"
        np.savez_compressed(file, t=clock, **forecasts)
        log[scenario] = dict(
            first=int(clock[0]),
            last=int(clock[-1]),
            cutoff=int(t[-1] - gap * 3600),
            sha256=digest(file),
            adjusted=support,
        )
    (DIR / f"{c}.json").write_text(json.dumps(log, indent=2) + "\n")
    print(c, len(log["usual"]["adjusted"]), flush=True)


if __name__ == "__main__":
    for c in sys.argv[1:] or CASES:
        create(c)
