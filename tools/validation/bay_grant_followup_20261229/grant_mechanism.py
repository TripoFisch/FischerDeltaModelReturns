"""Within-month hydraulic reconstruction with frozen response to a neighboring gauge."""

import numpy as np

from grant_direction import shifted, turns


def matches(a, b):
    cursor = 0
    delta = []
    for i in a:
        while cursor < len(b) and b[cursor] < i - 6:
            cursor += 1
        if cursor < len(b) and b[cursor] <= i + 6:
            delta.append(i - b[cursor])
            cursor += 1
    return delta


def measure(pred, target):
    actual, seg = turns(target)
    model, other = turns(pred)
    assert np.array_equal(seg, other)
    pairs = []
    for section in np.unique(seg[actual]):
        for sign in (1, -1):
            a = actual[(sign * target[actual] > 0) & (seg[actual] == section)]
            b = model[(sign * pred[model] > 0) & (seg[model] == section)]
            pairs.extend(matches(a, b))
    d = pred - target
    return {
        "rmse": np.sqrt(np.nanmean(d**2)),
        "observed": len(actual),
        "miss": len(actual) - len(pairs),
        "false": len(model) - len(pairs),
        "timing_min": np.mean(np.abs(pairs)) * 15 if pairs else None,
        "bias": np.nanmean(d),
        "error_hours": 0.25 * np.sum(pred * target < 0),
    }


def fit(x, y, valid):
    return np.linalg.lstsq(x[valid], y[valid], rcond=None)[0]


def features(x, y):
    # Only this 14-day training block may determine the lag and break point.
    common = np.isfinite(x + y)
    center = x[common].mean()
    scale = x[common].std()
    assert scale > 0
    base = (x - center) / scale
    best = np.inf
    lag = 0
    matrix = np.column_stack([shifted(base, -i) for i in range(17)])
    use = common & np.isfinite(matrix).all(1)
    if use.mean() >= 0.8:
        for i in range(17):
            inp = np.column_stack([np.ones(len(x)), matrix[:, i]])
            err = (inp @ fit(inp, y, use) - y)[use]
            if np.mean(err**2) < best:
                lag, best = i, np.mean(err**2)
    else:
        return None
    return center, scale, lag


def designs(x, tide, settings):
    center, scale, lag = settings
    z = (x - center) / scale
    late = shifted(z, -lag)
    one = np.ones(len(x))
    return {
        "linear": np.column_stack((one, z)),
        "split": np.column_stack((one, z, np.maximum(z, 0))),
        "quadratic": np.column_stack((one, z, z**2)),
        "delayed": np.column_stack((one, late)),
        "delayed_split": np.column_stack((one, late, np.maximum(late, 0))),
        "harmonic": tide,
    }


def reconstruct(source, target, offset):
    n = 14 * 96
    t = np.arange(len(source)) * 0.25
    phase = 2 * np.pi * np.outer(t, 1 / np.array([12.4206012, 12, 23.93447, 25.81934]))
    tide = np.column_stack((np.ones(len(t)), np.cos(phase), np.sin(phase)))
    a, b = slice(0, n), slice(-n, None)
    u = shifted(source[a], offset)
    v = target[a]
    if np.isfinite(u + v).sum() < 0.8 * n:
        return {"unsupported": True}
    settings = features(u, v)
    if settings is None:
        return {"unsupported": True}
    train = designs(u, tide[a], settings)
    ok = np.isfinite(v + train["delayed"][:, 1] + u)
    if ok.mean() < 0.8:
        return {"unsupported": True}
    weights = {k: fit(m, v, ok) for k, m in train.items()}
    z = shifted(source[b], offset)
    test = designs(z, tide[b], settings)
    valid = np.isfinite(target[b] + test["delayed"][:, 1] + z)
    if valid.mean() < 0.8:
        return {"unsupported": True}
    y = np.where(valid, target[b], np.nan)
    scores = {
        k: measure(np.where(valid, m @ weights[k], np.nan), y) for k, m in test.items()
    }
    a = scores["linear"]
    for r in scores.values():
        r["pass"] = (
            r["rmse"] < a["rmse"]
            and r["miss"] <= a["miss"]
            and r["false"] <= a["false"]
        )
    return {
        "n": valid.sum(),
        "training": ok.sum(),
        "settings": settings,
        "weights": weights,
        "scores": scores,
    }
