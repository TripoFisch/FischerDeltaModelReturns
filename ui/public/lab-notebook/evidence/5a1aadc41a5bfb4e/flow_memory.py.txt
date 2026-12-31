"""Use paired 25-hour averages to estimate responses to changing discharge."""

from itertools import combinations

import numpy as np

H = 3600
NAMES = ("flat", "load", "response", "lagged")


def hours(t, x, end):
    age = (end - t) // H
    take = (age >= 0) & (age < 25)
    bins = age[take].astype(int)
    valid = np.bincount(bins, minlength=25) > 0
    if valid.sum() < 20 or not np.any(valid[:3]) or not np.any(valid[-3:]):
        return None
    return (
        np.bincount(bins, x[take], minlength=25)[valid]
        / np.bincount(bins, minlength=25)[valid]
    )


def train(tq, q, tc, c, issue):
    if not (len(tq) and len(tc)):
        return {}, 0
    for t, x in ((tq, q), (tc, c)):
        if not (
            len(t) == len(x)
            and np.all(np.diff(t) > 0)
            and t[-1] <= issue
            and np.all(np.isfinite(x))
        ):
            raise ValueError("invalid history")
    stop = min(tq[-1], tc[-1])
    records = {}
    for i in range(28):
        end = stop - 25 * H * i
        a = hours(tq, q, end)
        b = hours(tc, c, end)
        if (
            a is None
            or b is None
            or abs(a.mean()) < 1.0e-6
            or 2 * abs(a.mean()) < np.mean(np.abs(a))
        ):
            continue
        records[i] = (a.mean(), b.mean())
    if len(records) < 8:
        return {}, 0
    sign = int(np.sign(np.median([v[0] for v in records.values()])))
    oriented = {i: (sign * a, b) for i, (a, b) in records.items() if sign * a > 0}
    if len(oriented) < 8 or len(oriented) * 4 < len(records) * 3:
        return {}, 0
    return oriented, sign


def estimate(records, lag):
    pairs = [
        (np.log(records[k + lag][0]), b)
        for k, (_, b) in records.items()
        if k + lag in records
    ]
    if len(pairs) < 8:
        return None
    spread = max(1.0e-6, np.diff(np.quantile([q for q, c in pairs], [0.25, 0.75]))[0])
    slopes = [
        (y - x) / (b - a)
        for (a, x), (b, y) in combinations(pairs, 2)
        if abs(b - a) >= spread
    ]
    return float(np.median(slopes)) if len(slopes) >= 8 else None


def means(h, x, absolute=False):
    if not (
        len(h) == len(x)
        and h[0] == 0
        and h[-1] >= 25
        and np.all(np.diff(h) > 0)
        and max(np.diff(h)) <= 6
        and np.all(np.isfinite(x))
    ):
        raise ValueError("unsupported forecast grid")
    out = []
    for start in np.clip(h - 12.5, 0, h[-1] - 25):
        end = start + 25
        t = np.r_[start, h[(h > start) & (h < end)], end]
        y = np.interp(t, h, x)
        if absolute:
            # Split zero crossings to integrate |Q|, even between samples.
            cut = np.where(y[1:] * y[:-1] < 0)[0]
            if len(cut):
                cross = t[cut] - y[cut] * np.diff(t)[cut] / np.diff(y)[cut]
                t = np.sort(np.r_[t, cross])
                y = np.interp(t, h, x)
            y = np.abs(y)
        out.append(np.diff(t) @ (y[1:] + y[:-1]) / 50.0)
    return np.array(out)


def predict(tq, q, tc, c, issue, pub, targets, flow, baseline):
    records, sign = train(tq, q, tc, c, issue)
    unchanged = dict.fromkeys(NAMES, baseline)
    h = (targets - issue) / H
    diag = {"blocks": len(records), "direction": sign, "support": 0}
    if not records:
        return unchanged, diag
    forecast = sign * means(h, flow)
    gross = means(h, flow, True)
    valid = (forecast > 1.0e-6) & (2 * forecast >= gross)
    if not valid[0]:
        return unchanged, diag
    level = means(h, baseline)
    c0 = level[0]
    history = [b for _, b in records.values()]
    base = np.quantile(history, 0.1)
    bound = np.ptp(history)
    coef = estimate(records, 0)
    lagged = estimate(records, 1)
    weight = np.clip(((targets - pub) / H - 24) / 25.0, 0, 1)
    diag.update(
        {
            "support": int(np.sum(valid & (weight > 0))),
            "slope": coef,
            "slope_lag": lagged,
            "q0": float(forecast[0]),
            "q_end": float(forecast[-1]),
            "range": float(bound),
        }
    )
    curves = {}
    for name in NAMES:
        if name == "lagged" and lagged is None or name == "response" and coef is None:
            curves[name] = baseline
            continue
        gate = valid.copy()
        if name == "lagged":
            previous = np.maximum(h - 25.0, 0)
            gate &= np.interp(previous, h, valid.astype(float)) == 1.0
            use = np.interp(previous, h, forecast)
        else:
            use = forecast
        ratio = np.where(gate, use / forecast[0], 1.0)
        if name == "flat":
            change = np.zeros(len(h))
        elif name == "load":
            change = max(0.0, c0 - base) * (1.0 / ratio - 1.0)
        else:
            change = (lagged if name == "lagged" else coef) * np.log(ratio)
        replacement = c0 + np.clip(change, -bound, bound) - level
        values = np.maximum(0.0, baseline + np.where(gate, weight * replacement, 0.0))
        assert np.isfinite(values).all() and np.array_equal(
            values[weight == 0], baseline[weight == 0]
        )
        curves[name] = values
        diag["end_" + name] = float(values[-1] - baseline[-1])
    return curves, diag
