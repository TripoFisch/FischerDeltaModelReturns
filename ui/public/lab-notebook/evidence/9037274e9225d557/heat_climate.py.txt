"""A passive relaxation of water-temperature anomalies relative to earlier seasons."""

from datetime import UTC, datetime

import numpy as np

H = 3600
DAY = 24 * H
REFERENCE = datetime(2000, 1, 1, 8, tzinfo=UTC).timestamp()
SHIFTS = ("absolute", "median28", "mean7")
ARMS = ("restore", "normal", "median28", "mean7", "median14", "mean14")


def background(clock):
    phase = 2 * np.pi * (clock - REFERENCE) / (365.2425 * DAY)
    return np.column_stack(
        (
            np.ones(len(phase)),
            np.cos(phase),
            np.sin(phase),
            np.cos(2 * phase),
            np.sin(2 * phase),
        )
    )


def series(year):
    start = datetime(year, 1, 1, 8, tzinfo=UTC).timestamp()
    end = datetime(year, 12, 4, 8, tzinfo=UTC).timestamp()
    return np.arange(start + DAY, end + DAY, DAY).astype("int64")


def daily(readings, ends):
    """Days end at 08 UTC. A reading on the issue clock closes the current day."""
    assert (np.diff(ends) == DAY).all()
    ids = ((ends[-1] - readings[:, 0]) // DAY).astype(int)
    use = (ids >= 0) & (ids < len(ends))
    ids = len(ends) - 1 - ids[use]
    n = np.bincount(ids, minlength=len(ends))
    assert n.max() <= 24
    m = np.bincount(ids, weights=readings[use, 1], minlength=len(ends)) / np.maximum(
        n, 1
    )
    m[n < 18] = np.nan
    return m


def episodes(x):
    out = np.full((3, len(x)), np.nan)
    out[0] = x
    for k, span in enumerate((28, 7), start=1):
        old = np.lib.stride_tricks.sliding_window_view(x[:-1], span)
        ok = np.isfinite(old).sum(1) >= np.ceil(0.75 * span)
        avg = np.nanmedian if span == 28 else np.nanmean
        out[k, span:][ok] = x[span:][ok] - avg(old[ok], axis=1)
    return out


def fit(archive):
    """Require three years with at least 60% of each quarter of the archive."""
    periods, info = [], {}
    for year, a in archive.items():
        assert 2019 <= year <= 2022
        t = series(year)
        data = daily(a, t)
        ok = np.isfinite(data)
        parts = np.array_split(ok, 4)
        acceptable = all(np.mean(p) >= 0.60 for p in parts)
        info[str(year)] = {"days": int(ok.sum()), "qualified": bool(acceptable)}
        if acceptable:
            periods.append((background(t - DAY / 2), data))
    if len(periods) < 3:
        return {"support": info}
    X = np.concatenate([z for z, _ in periods])
    y = np.concatenate([v for _, v in periods])
    ok = np.isfinite(y)
    w, _, rank, _ = np.linalg.lstsq(X[ok], y[ok], rcond=None)
    assert rank == 5
    r = [episodes(v - z @ w) for z, v in periods]
    memory = {}
    for step in (1, 14):
        before = np.concatenate([p[:, :-step] for p in r], axis=1)
        after = np.concatenate([p[:, step:] for p in r], axis=1)
        good = np.isfinite(before + after)
        product = np.where(good, before * after, 0).sum(1)
        weight = np.where(good, before**2, 0).sum(1)
        assert np.all(weight > 0)
        memory[str(step)] = np.clip(product / weight, 0, 1).tolist()
    return {"support": info, "wave": w.tolist(), "memory": memory}


def forecast(a, t, params, baseline):
    """Preserve hourly sun and tide unless explicitly replacing the seasonal increment."""
    y = np.repeat(baseline[:, 5, None], len(ARMS), axis=1)
    if "wave" not in params or not np.array_equal(baseline[:, 5], baseline[:, 4]):
        return y
    assert a[-1, 0] <= t and (np.diff(a[:, 0]) > 0).all()
    clock = t + np.arange(-28, 1) * DAY
    residual = daily(a, clock) - background(clock - DAY / 2) @ params["wave"]
    labels = episodes(residual)[:, -1]
    if not np.isfinite(labels[0]):
        return y
    age = (t - a[-1, 0]) / DAY
    lead = np.arange(1, 337) / 24 + age
    for k, (mode, lag) in enumerate(((0, 1), (0, 1), (1, 1), (2, 1), (1, 14), (2, 14))):
        if np.isfinite(labels[mode]):
            factor = params["memory"][str(lag)][mode] ** (lead / lag)
            y[:, k] += (factor - 1) * labels[mode]
    cycle = background(t + (np.arange(1, 337) * H)) @ params["wave"]
    start = background(a[-1:, 0]) @ params["wave"]
    y[:, 1] += baseline[:, 2] - baseline[:, 4] + cycle - start
    return y
