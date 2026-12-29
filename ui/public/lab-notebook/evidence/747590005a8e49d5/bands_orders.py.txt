"""Observed flow variability as a separate source of discharge uncertainty."""

from datetime import timedelta
from functools import lru_cache

import numpy as np

from calibrate_orders import river
from forecast_orders import AF, day_fields, distribution, limits
from score_orders import fields, interval


@lru_cache
def history():
    train = river()
    assert max(d.year for d in train) <= 2022
    paths = {}
    for lead in range(1, 15):
        pairs = [
            (v, train[d + timedelta(days=lead)])
            for d, v in train.items()
            if d.month in (1, 2, 11, 12) and v > 0 and d + timedelta(days=lead) in train
        ]
        paths[lead] = np.asarray(pairs).T
    return paths


def alternatives(x, f, q, fit, active, risk):
    last = x["latest"]["KWK20"]
    pred = q[risk]
    stable = abs(pred - last) <= 0.05 * last
    recent = x["recent"]
    prev = recent["KWK20"][-3:]
    past = np.median(prev)
    jump = prev[-1] - prev[0]
    # Preserve a measured change but do not extrapolate a 3-day trend.
    centered = np.clip(past + 0.5 * jump, prev.min(), prev.max())
    levels = {"prior": prev[-1], "median3": past, "recent_step": centered}
    proposal = {k: np.where(stable, v, pred) for k, v in levels.items()}
    paths = f["hefs"][:, 0]
    med = np.median(paths, axis=1)
    curve = limits(x, med[:, None], fit)["wet"][:, 0]
    required = (
        x["latest"]["SHA15"] + AF * np.cumsum(med - recent["SHA23"][-3:].mean()) - curve
    )
    triggered = (required > 0).any()
    if not np.isfinite(required).all():
        triggered = True
    rising = (x["latest"]["SHA15"] > recent["SHA15"][-3]) and (
        x["latest"]["SHA76"] > recent["SHA76"][-3:].mean()
    )
    proposal["storage"] = np.where(triggered, pred, past)
    proposal["rising"] = np.where(rising, pred, past)
    return proposal


def spread(x, f, p, fit, method, risk):
    _, members = distribution(x, f, fit, method)
    lo, hi = np.quantile(members, (0.1, 0.9), axis=1)
    options = {"raw": [lo, hi], "meter": [lo * 0.95, hi * 1.05]}
    effects = {"daily": [], "relative": [], "conditioned": [], "pooled": []}
    th = fit["outlet_threshold"]
    last = x["latest"]["KWK20"]
    for j, (base, nextday) in history().items():
        change = nextday - base
        effects["daily"].append(np.quantile(change, (0.1, 0.9)))
        effects["relative"].append(np.quantile(change / base, (0.1, 0.9)) * last)
        subset = (base > th) == (last > th)

        # Use a product of empirical samples, not a joint probability model.
        wave = members[j - 1] - members[j - 1].mean()
        pool = wave[:, None] + change[subset][None, :]
        effects["conditioned"].append(
            np.quantile(pool, (0.1, 0.9)) if subset.sum() >= 10 else [np.nan, np.nan]
        )
        effects["pooled"].append(
            np.quantile(wave[:, None] + change[None, :], (0.1, 0.9))
        )
    for key, z in effects.items():
        low, high = np.asarray(z).T
        if key in ("conditioned", "pooled"):
            a, b = p[risk] + low, p[risk] + high
        else:
            a, b = lo + low, hi + high
        options[key] = [np.maximum(0, a), np.maximum(0, b)]
    return options


def summary(arr, fit, methods):
    y, _p = fields(arr, "KWK20")
    stages = {}
    start = []
    for (k, d), v in arr.items():
        x = v["x"]
        start.append(x["latest"]["KWK20"])
        bands = spread(
            x,
            day_fields(k, d),
            v["q"]["KWK20"],
            fit,
            methods["anticipation"],
            methods["risk"],
        )
        for method, vals in bands.items():
            stages.setdefault(method, []).append(vals)
    groups = {}
    raised = np.asarray(start) > fit["outlet_threshold"]
    for k, take in (
        ("all", np.ones(len(start), dtype=bool)),
        ("elevated", raised),
        ("ordinary", ~raised),
    ):
        groups[k] = {}
        for key, v in stages.items():
            a, b = np.stack(v)[take].transpose(1, 0, 2)
            groups[k][key] = interval(y[take], a, b)
    groups["support"] = {
        j: [len(a), int((a > fit["outlet_threshold"]).sum())]
        for j, (a, b) in history().items()
    }
    return groups
