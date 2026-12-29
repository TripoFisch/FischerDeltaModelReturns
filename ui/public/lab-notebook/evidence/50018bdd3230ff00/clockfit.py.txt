"""Forecast local salt using only records through the simulated launch."""

from functools import lru_cache

import numpy as np
from admittance import astronomy
from envelope import predict
from further import products

from catalog import DAY

W = 7 * DAY
CYCLE = 100


def ceiling(z):
    return np.clip(z, 1.0, 60000.0)


@lru_cache(maxsize=64)
def matrix(first, n):
    q = astronomy(first + np.arange(n) * 900)
    return np.column_stack([q, q[:, 0] * q[:, 1], q[:, 1] ** 2])


def waves(t):
    assert np.all(np.diff(t) == 900)
    return matrix(int(t[0]), len(t))


def least(A, values):
    ok = np.isfinite(values)
    b, _, rank, _ = np.linalg.lstsq(A[ok], values[ok], rcond=None)
    if rank != A.shape[1]:
        raise ValueError("rank")
    return b


def summary(v):
    q = np.flatnonzero(np.isfinite(v))
    end = np.flatnonzero(np.isfinite(v[-CYCLE:]))
    gaps = np.diff(end) * 15
    times = (len(v) - 1 - q) // 4
    hours = len(np.unique(times))
    last = int((len(v) - 1 - q[-1]) * 15) if len(q) else None
    ch = len(np.unique(end // 4))
    cadence = bool(
        len(gaps) and ch >= 20 and end[0] < 12 and end[-1] >= 88 and max(gaps) <= 180
    )
    return {
        "n": len(q),
        "hours": hours,
        "last": last,
        "closing": len(end),
        "closing_hours": ch,
        "median": float(np.median(gaps)) if len(gaps) else None,
        "accepted": bool(
            hours >= 126 and last is not None and last <= 180 and np.ptp(v[q]) > 0
        ),
        "hourly": cadence,
    }


def stand(t, x, future, check=False):
    stamp = t[-1]
    h = (t - stamp) / 86400.0
    a, b = waves(t), waves(future)
    result = {}
    for k, idx in (
        ("basic", [0, 1]),
        ("product", [0, 1, 2, 3]),
        ("square", [0, 1, 3]),
        ("cross", [0, 1, 2]),
    ):
        A = np.column_stack([np.ones(len(x)), h, a[:, idx].real, a[:, idx].imag])
        B = np.column_stack([b[:, idx].real, b[:, idx].imag])
        coef = least(A, x)[2:]
        tide = B @ coef
        resid = (x - A[:, 2:] @ coef)[-CYCLE:]
        p = np.nanpercentile(resid, [10.0, 90.0])
        result[k] = tide + np.nanmean(resid)
        result[k + "Wave"] = tide
        result[k + "Center"] = tide + p.mean()
    raw = np.column_stack([np.ones(len(t)), a[:, :2].real, a[:, :2].imag])
    coef = least(raw, x)
    noise = x - raw @ coef
    recent = np.nanmean(noise[-CYCLE:])
    level = least(np.column_stack([np.ones(len(t)), h]), noise)[0]
    delta = (
        np.sign(recent) * min(abs(recent), abs(level)) if recent * level > 0 else 0.0
    )
    result["tied"] = ceiling(
        np.column_stack([np.ones(len(b)), b[:, :2].real, b[:, :2].imag]) @ coef + delta
    )
    result["hold"] = np.full(len(b), x[np.isfinite(x)][-1])
    result["mean"] = np.full(len(b), np.nanmean(x[-CYCLE:]))
    if check:
        earlier = predict(t, future, x)["tied_agreed"]
        np.testing.assert_allclose(result["tied"], earlier, rtol=1.0e-8, atol=0.00001)
        previous = products(t, x, future)
        for tag, v in previous.items():
            np.testing.assert_allclose(
                result[tag + "Wave"], v, rtol=1.0e-8, atol=0.00001
            )
    return result


def extension(v, view):
    tied = view["tied"]
    old = v[-200:-100]
    fresh = v[-100:]
    result = {"move": tied.copy(), "uniform": tied.copy(), "wrong": tied.copy()}
    if min(np.isfinite(u).sum() for u in (old, fresh)) >= 75:
        latest = np.nanpercentile(fresh, [10.0, 90.0])
        span = np.ptp(latest)
        if span > max(5.0, 0.03 * latest.mean()):
            changes = np.clip(latest - np.nanpercentile(old, [10.0, 90.0]), -span, span)
            a = np.clip((tied - latest[0]) / span, 0.0, 1.0)
            dx = (1.0 - a) * changes[0] + a * changes[1]
            result.update(
                move=ceiling(tied + dx),
                uniform=ceiling(tied + changes.mean()),
                wrong=ceiling(tied - dx),
            )
    return result


def restore(t, x, ft, now, origin):
    first = ceiling(origin["basic"])
    current = x[-100:]
    mask = np.isfinite(current)
    assert mask.sum() >= 75
    matched = current[mask] - first[:100][mask]
    mean = matched.mean()
    central = np.median(matched)
    model = np.percentile(first[:100], [10.0, 90.0])
    midpoint = (
        np.nanpercentile(current, [10.0, 90.0]).mean() - model.mean()
        if np.ptp(model) > max(5.0, 0.03 * model.mean())
        else mean
    )
    ref = stand(ft, first, ft)
    h = np.arange(1, len(ft) + 1) / 4.0
    decay = np.exp(-h / 120.0)
    old = 0.5 * (now["basicWave"] - ref["basicWave"])
    extra = 0.5 * (now["productWave"] - ref["productWave"])

    def add(amount, change=0.0, duration=decay):
        return ceiling(np.maximum(0.0, first + duration * amount) + change)

    return {
        "background": first,
        "fade": add(mean),
        "travel": add(mean, old),
        "compound": add(mean, extra),
        "center": add(midpoint, old),
        "combined": add(midpoint, extra),
        "robust": add(central, extra),
        "oneDay": add(midpoint, extra, np.exp(-h / 25.0)),
        "steady": add(midpoint, extra, 1.0),
    }
