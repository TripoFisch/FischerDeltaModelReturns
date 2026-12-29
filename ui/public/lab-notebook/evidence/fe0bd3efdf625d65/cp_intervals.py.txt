"""Empirical day-14 interval performance. All adaptive residuals predate issue."""

from datetime import UTC, datetime

import numpy as np

from cp_model import DAY, GROUPS
from cp_source import read

METHODS = ("last", "mean", "base", "pulse", "autumn")


def radius(values):
    e = np.abs(values[np.isfinite(values)])
    if e.size < 20:
        return np.nan
    k = min(len(e), int(np.ceil(0.8 * (len(e) + 1))))
    return np.partition(e, k - 1)[k - 1]


def assess(error, r, ok):
    use = np.isfinite(error) & np.isfinite(r) & ok
    delta = error[use]
    x = r[use]
    if not len(x):
        return {"n": 0}
    inside = np.abs(delta) <= x
    score = 2 * x + 10 * np.maximum(np.abs(delta) - x, 0)
    return {
        "n": len(x),
        "cover": inside.mean(),
        "width": 2 * x.mean(),
        "score": score.mean(),
        "hotter": (delta > x).sum(),
        "cooler": (delta < -x).sum(),
    }


def checks(year, launch, dates, truth, pred):
    now = dates[:, -1]
    assert np.all(now == launch + DAY * 14)
    errors = {k: truth[:, :, -1] - pred[k][:, :, -1] for k in METHODS}
    previous = None if year == 2023 else read("limits-2023")["future_training"]
    levels = {}
    learned = {}
    for method, x in errors.items():
        dynamic = np.full(x.shape, np.nan)
        for j, issue in enumerate(launch):
            eligible = now <= issue - DAY
            assert not eligible[j:].any()
            for i in range(8):
                dynamic[j, i] = radius(x[eligible, i])
        levels[method] = {"recent": dynamic}
        if previous is None:
            value = [radius(z) for z in x.T]
            assert np.isfinite(value).all()
            learned[method] = value
        else:
            fixed = np.broadcast_to(np.asarray(previous[method]), x.shape)
            levels[method]["fixed"] = fixed
    out = {"future_training": learned}
    months = np.asarray([datetime.fromtimestamp(int(u), UTC).month for u in launch])
    same = np.all(
        np.stack([np.isfinite(a) for r in levels.values() for a in r.values()]), 0
    )
    for region, k in GROUPS.items():
        scores = {}
        for method, x in errors.items():
            scores[method] = {}
            for kind, r in levels[method].items():
                active = x[:, k]
                limit = r[:, k]
                eligible = same[:, k]
                overall = assess(active, limit, eligible)
                if kind == "fixed":
                    overall["all_fixed"] = assess(active, limit, np.ones_like(eligible))
                overall["months"] = {
                    str(m): assess(
                        active[months == m], limit[months == m], eligible[months == m]
                    )
                    for m in (8, 9, 10, 11)
                }
                overall["gauges"] = [
                    assess(a, b, c)
                    for a, b, c in zip(active.T, limit.T, eligible.T, strict=True)
                ]
                scores[method][kind] = overall
        out[region] = scores
    return out
