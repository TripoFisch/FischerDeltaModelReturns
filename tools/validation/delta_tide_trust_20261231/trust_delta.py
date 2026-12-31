"""Station-only tide range and trend estimates. Inputs end at nominal issue."""

from itertools import pairwise

import numpy as np
from fdmr_runner import baselines
from salinit import H, fit, propose

LABELS = ("amplitude", "envelope", "trust", "combined")


def blocks(ts, x, tide, issue):
    age = (issue - ts) / H
    out = {}
    for lag in range(6):
        pick = (age >= lag * 25) & (age < (lag + 1) * 25)
        if np.sum(pick) >= 12 and np.ptp(ts[pick]) >= 12 * H:
            out[lag] = x[pick], tide[pick]
    return out


def scale(block):
    if len(block) < 3:
        return 1.0
    a = b = 0.0
    for values, tide in block.values():
        tide = tide - np.median(tide)
        a += tide @ (values - np.median(values))
        b += tide @ tide
    if b <= 1e-18:
        return 1.0
    return float(np.clip((a + b / len(block)) / (b + b / len(block)), 0.0, 2.0))


def rate_and_variance(block, factor):
    if len(block) < 3:
        return None, None
    level = []
    energy = []
    for lag, (v, t) in sorted(block.items()):
        r = v - factor * t
        mid = np.median(r)
        level.append((lag, mid))
        energy.extend((r - mid) ** 2)
    speed = [abs(v - w) / np.sqrt(j - i) for (i, v), (j, w) in pairwise(level)]
    return float(np.median(speed)), float(np.mean(energy))


def confidence(h, forecast, tide, noise):
    if noise is None or h[-1] < 25:
        return 0.0
    first = h < 25
    err = np.mean((forecast[first] - tide[first]) ** 2)
    return float(err / (err + noise)) if err > 1e-18 else 0.0


def adapt(ts, x, issue, h, model):
    status, control = propose(ts, x, issue, h, model)
    if not control:
        return status, control, {}, {}
    shape = baselines.fit_tide(ts, x, issue)[0][1:]
    harmonic = baselines.harmonics(ts - issue)[:, 1:] @ shape
    target = baselines.harmonics(h * H)[:, 1:] @ shape
    block = blocks(ts, x, harmonic, issue)
    factor = scale(block)
    base, trend, damping = fit(ts, x, issue, h, model)
    recent = ts >= issue - 25 * H
    changed = np.median(x[recent] - factor * harmonic[recent]) + factor * target
    rise = trend * damping
    speed, noise = rate_and_variance(block, 1.0)
    rate, scatter = rate_and_variance(block, factor)
    trust = confidence(h, model, base, noise)
    combined = confidence(h, model, changed, scatter)

    def capped(rate):
        if rate is None:
            return rise
        bound = rate * np.sqrt(h / 25.0)
        return np.clip(rise, -bound, bound)

    def mix(w, est):
        return (1.0 - w) * model + w * np.maximum(0.0, est)

    curves = {
        "amplitude": np.maximum(0.0, changed + rise),
        "envelope": np.maximum(0.0, base + capped(speed)),
        "trust": mix(trust, base + rise),
        "combined": mix(combined, changed + capped(rate)),
    }
    assert all(np.isfinite(z).all() and (z >= 0).all() for z in curves.values())
    return (
        status,
        control,
        curves,
        {
            "blocks": len(block),
            "amplitude": factor,
            "speed": speed,
            "trust": trust,
            "combined": combined,
            "rate": rate,
        },
    )
