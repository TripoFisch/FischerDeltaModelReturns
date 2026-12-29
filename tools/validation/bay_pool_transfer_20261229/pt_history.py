"""Earlier local trajectories, daily changes and issue-time uncertainty."""

import numpy as np
from pw_models import CONTROLS
from pw_score import day, summary

from pt_source import WAVES, H, read

CHOICE = {"T": "two_paths", "O": "river_pulse"}
OLD = {"T": "shear_direct", "O": "river_pulse"}
TRIALS = ("local_analog", "drift", "damped_drift")


def history(x, y, times, starts, t, data, age):
    assert np.isfinite(x).all()
    levels = x[:, 0, :, -24:].mean(axis=2)
    movements = levels - x[:, 0, :, :24].mean(axis=2)
    gap = x[:, 1, :, -24:].mean(axis=2) - levels
    feature = np.concatenate((levels, movements, gap), axis=1) / np.array(
        [1.0, 0.5, 0.5, 0.2, 0.5, 0.2]
    )
    full = np.isfinite(y[:, 0]).all(axis=(1, 2))
    scale = np.arange(1, 337) + age
    results = {q: {} for q in CHOICE}
    support = []
    daily = np.stack([day(y[:, 0, j]) for j in (0, 1)], axis=1)
    reference = np.repeat(levels[:, :, None], 336, axis=-1)
    analog = reference.copy()
    drift = reference.copy()
    damped = reference.copy()
    for i, j in enumerate(starts):
        assert times[i, 0] - t[j] == (age + 1) * H
        recent = np.flatnonzero(full & (times[:, -1] <= t[j]))
        matches = []
        if len(recent) >= 5:
            distances = np.linalg.norm(feature[recent] - feature[i], axis=1)
            picked = recent[np.argsort(distances, kind="stable")[:5]]
            assert (times[picked, -1] <= t[j]).all()
            increment = daily[picked] - levels[picked, :, None]
            analog[i] += np.repeat(np.median(increment, axis=0), 24, axis=1)
            matches = picked.tolist()
        # The seventh trailing daily mean ends exactly at the last input.
        trend_ok = False
        if j >= 167:
            previous = data[0, :, j - 167 : j + 1].reshape(2, 7, 24)
            if np.isfinite(previous).all():
                trend_ok = True
                means = previous.mean(axis=-1)
                slope = means @ np.arange(-3.0, 4.0) / 28.0
                elapsed = (scale + 11.5) / 24.0
                drift[i] += slope[:, None] * elapsed
                damped[i] += slope[:, None] * 3.0 * (1.0 - np.exp(-elapsed / 3.0))
        support.append(
            {"analog_options": len(recent), "used": matches, "recent_trend": trend_ok}
        )
    for j, q in enumerate(CHOICE):
        # Keep unsupported extrapolations visible for this trial.
        for name, a in zip(TRIALS, (analog, drift, damped), strict=True):
            results[q][name] = a[:, j]
            assert np.isfinite(a).all()
    return results, support


def coverage(residual, low, high, mask):
    take = mask & np.isfinite(residual + low + high)
    r = residual[take]
    if not len(r):
        return {"n": 0}
    lo = low[take]
    hi = high[take]
    loss = hi - lo + 10.0 * np.maximum(np.maximum(lo - r, r - hi), 0.0)
    return {
        "n": len(r),
        "coverage": np.mean((r >= lo) & (r <= hi)),
        "width": np.mean(hi - lo),
        "loss": np.mean(loss),
        "error": summary(r),
    }


def uncertainty(f, y, times, starts, t, independent):
    n = len(y)
    output = {}
    old = read("bands", WAVES)
    for index, q in enumerate(CHOICE):
        rows = {}
        common = np.ones((n, 14), bool)
        for method in (*CONTROLS, CHOICE[q]):
            res = day(y[:, 0, index] - f[q][method])
            lo = np.full_like(res, np.nan)
            hi = lo.copy()
            for l in range(14):
                ends = times[:, 24 * l + 23]
                for i, j in enumerate(starts):
                    known = (ends <= t[j]) & np.isfinite(res[:, l])
                    assert not known[i:].any()
                    if known.sum() >= 8:
                        lo[i, l], hi[i, l] = np.quantile(res[known, l], [0.1, 0.9])
            rows[method] = (res, lo, hi)
            common &= np.isfinite(lo + hi + res)
            # The original early-season envelope is a comparison only.
            # For the two-path temperature this is a transferred error band.
            limits = old[q][OLD[q] if method == CHOICE[q] else method]
            low, high = np.array(limits).T
            rows["fixed_" + method] = (
                res,
                np.broadcast_to(low, res.shape),
                np.broadcast_to(high, res.shape),
            )
        record = {"eligible": common.sum(axis=0).tolist(), "limit": 8}
        disjoint = np.zeros(n, bool)
        disjoint[independent] = True
        for name, (res, lo, hi) in rows.items():
            record[name] = {
                "common": coverage(res, lo, hi, common),
                "day14": coverage(res[:, -1], lo[:, -1], hi[:, -1], common[:, -1]),
                "independent14": coverage(
                    res[:, -1], lo[:, -1], hi[:, -1], disjoint & common[:, -1]
                ),
                "by_day": [
                    coverage(res[:, i], lo[:, i], hi[:, i], common[:, i])
                    for i in range(14)
                ],
            }
        output[q] = record
    return output
