"""Quarter-hour exposure and paired hydraulic contrasts on the original signed flows."""

import numpy as np


def shifted(a, steps):
    b = np.roll(a, -steps, axis=0)
    if steps < 0:
        b[:-steps] = np.nan
    if steps > 0:
        b[-steps:] = np.nan
    return b


def turns(x):
    good = np.isfinite(x)
    seq = np.flatnonzero(good & (x != 0))
    group = np.cumsum(~good)
    same = group[seq[1:]] == group[seq[:-1]]
    change = np.signbit(x[seq[1:]]) != np.signbit(x[seq[:-1]])
    return seq[1:][same & change], group


def shape(q):
    v = q[np.isfinite(q)]
    if not len(v) or not np.any(v):
        return {}
    pos, neg = np.maximum(v, 0).sum(), np.maximum(-v, 0).sum()
    ix, seg = turns(q)
    short = (np.diff(ix) <= 4) & (np.diff(seg[ix]) == 0)
    short_ix = np.flatnonzero(short)
    mag = sum(abs(q[ix[i] : ix[i + 1]]).sum() for i in short_ix)
    return {
        "mean": v.mean(),
        "negative_share": neg / (pos + neg),
        "plus_Mm3": pos * 0.0009,
        "minus_Mm3": neg * 0.0009,
        "plus_turns": (q[ix] > 0).sum(),
        "minus_turns": (q[ix] < 0).sum(),
        "short": short.sum(),
        "short_negative": (q[ix[:-1][short]] < 0).sum(),
        "short_share": mag / (pos + neg),
        "low": np.quantile(v, 0.05),
        "high": np.quantile(v, 0.95),
        "mean_absolute": np.abs(v).mean(),
        "skew": ((v - v.mean()) ** 3).mean() / v.std() ** 3 if v.std() else None,
    }


def partitions(q):
    samples = q.reshape(-1, 96)
    valid = np.isfinite(samples)
    days = valid.sum(1)
    mean = np.nansum(samples, axis=1) / np.maximum(days, 1)
    return days, mean


def direction(data, mode):
    flows = {}
    for key, a in data.items():
        q = a[:, 0].copy()
        if mode == "clean":
            q[a[:, 1] == 1] = np.nan
        if mode == "approved":
            q[a[:, 2] != 1] = np.nan
        if key == "grant" and mode in ("earlier", "later"):
            q = shifted(q, -1 if mode == "earlier" else 1)
        if mode == "first30":
            q = q[: 30 * 96]
        flows[key] = q
    mask = np.isfinite(np.stack(list(flows.values()))).all(0)
    good = mask.reshape(-1, 96).sum(1) >= 0.9 * 96
    out = {"days": good.sum(), "scheduled": len(good)}
    if good.sum() < 10:
        return out
    drivers = partitions(np.where(mask, flows["grant"], np.nan))[1]
    if mode in ("higher", "lower"):
        # Diagnostic split by the daily net flow, never a model input.
        median = np.median(drivers[good])
        good &= (drivers >= median) if mode == "higher" else (drivers < median)
        out["days"] = good.sum()
        if good.sum() < 10:
            return out
    mask &= good.repeat(96)
    out["paired"] = mask.sum()
    for k, raw in flows.items():
        q = np.where(mask, raw, np.nan)
        mean = partitions(q)[1].repeat(96)
        centered = q - mean
        bounds = {"raw": shape(q), "anomaly": shape(centered)}
        if mode == "all":
            # Sensitivity to a signed offset 3% of local RMS. Not an error bound.
            std = np.sqrt(np.nanmean(q**2))
            for sign in (-1, 1):
                bounds[str(sign)] = shape(q + sign * 0.03 * std)
        out[k] = bounds
    return out
