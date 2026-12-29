"""Exact partial identification under shared binary outcomes and no imputation."""

import itertools

import numpy as np


def observed(seq, threshold, stress="primary"):
    z = seq.copy()
    if stress == "hour":
        z = z[..., 3::4]
    n = z.shape[-1]
    w = np.where(np.isfinite(z), z, -np.inf)
    count = np.isfinite(z).sum(-1)
    if stress == "remove":
        idx = w.argmax(-1)
        np.put_along_axis(w, idx[..., None], -np.inf, axis=-1)
        count = np.maximum(count - 1, 0)
    high = np.where(count > 0, w.max(-1), np.nan)
    required = 90 if stress == "dense" else 1
    high[count < required] = np.nan
    if stress == "hot":
        high += 0.3
    if stress == "cold":
        high -= 0.3
    complete = np.lib.stride_tricks.sliding_window_view(count == n, 7, axis=-1).all(-1)
    lower = np.lib.stride_tricks.sliding_window_view(high, 7, axis=-1).mean(-1)
    warm = lower > threshold + 1e-10
    cool = complete & ~warm
    # The masking stress invalidates a cool classification even on an
    # originally full day. A removed high could still change the conclusion.
    return warm, cool, lower, complete


def calls(w, c, p):
    u = ~(w | c)
    return {
        "hit": (w & p).sum(),
        "miss": (w & ~p).sum(),
        "false": (c & p).sum(),
        "quiet": (c & ~p).sum(),
        "possible_miss": ((w | u) & ~p).sum(),
        "possible_false": ((c | u) & p).sum(),
        "n": w.size,
        "warm": w.sum(),
        "cool": c.sum(),
        "unknown": u.sum(),
    }


def ranges(w, c, p, ref, d):
    assert not np.any(w & c)
    a = p.astype(int) - ref.astype(int)
    dates, index, n = np.unique(d, return_inverse=True, return_counts=True)
    for mask in (w, c):
        count = np.bincount(index, weights=mask.astype(int))
        assert np.all((count == 0) | (count == n))
    out = {}
    for k, if_hot, if_cold in [
        ("errors", -a, a),
        ("miss", -a, a * 0),
        ("false", a * 0, a),
    ]:
        first = np.where(c, if_cold, if_hot)
        second = np.where(w, if_hot, if_cold)
        h = np.bincount(index, weights=first)
        cool = np.bincount(index, weights=second)
        lo = np.minimum(h, cool)
        hi = np.maximum(h, cool)
        minimum = np.minimum(first, second).sum()
        maximum = np.maximum(first, second).sum()
        assert minimum <= lo.sum() <= hi.sum() <= maximum
        out[k] = {
            "count": [lo.sum(), hi.sum()],
            "rows": [minimum, maximum],
            "equal_date": [(lo / n).mean(), (hi / n).mean()] if dates.size else None,
        }
    return out


def check_small():
    # A mix of repeated days and conflicting calls. Enumerate all consistent
    # outcomes. The paired bounds must agree and invert under a model swap.
    tests = 0
    d = np.array([0, 0, 1, 2])
    for labels in itertools.product((-1, 0, 1), repeat=3):
        status = np.array(labels)[d]
        for p in (
            np.array([0, 1, 1, 0]),
            np.array([1, 1, 1, 0]),
            np.array([1, 1, 1, 1]),
        ):
            q = 1 - p
            left = ranges(status == 1, status == 0, p, q, d)
            right = ranges(status == 1, status == 0, q, p, d)
            outcomes = {k: [] for k in left}
            for truth in itertools.product((0, 1), repeat=3):
                z = np.array(truth)[d]
                if np.any((status >= 0) & (z != status)):
                    continue
                diff = np.abs(p - z) - np.abs(q - z)
                outcomes["errors"].append(diff.sum())
                outcomes["miss"].append(diff[z == 1].sum())
                outcomes["false"].append(diff[z == 0].sum())
            for k, v in outcomes.items():
                assert left[k]["count"] == [min(v), max(v)]
                assert left[k]["count"] == [-a for a in reversed(right[k]["count"])]
                assert (
                    left[k]
                    == ranges(
                        (status == 1)[::-1],
                        (status == 0)[::-1],
                        p[::-1],
                        q[::-1],
                        d[::-1],
                    )[k]
                )
            tests += 1
    return tests


def timing(w, c, p):
    any_hot = w.any(-1)
    complete = (w | c).all(-1)
    joint = any_hot & complete & p.any(-1)
    first = (p.argmax(-1) - w.argmax(-1))[joint]
    minimum = w.sum(-1)
    maximum = (~c).sum(-1)
    predicted = p.sum(-1)
    return {
        "runs": len(w),
        "resolved": complete.sum(),
        "duration": [minimum.sum(), maximum.sum()],
        "expected": predicted.sum(),
        "first_shift": first,
        "certain_short": (predicted < minimum).sum(),
        "certain_long": (predicted > maximum).sum(),
    }


def evidence(ok, d, w, c, p, ref):
    active = ok.all(-1)
    z = calls(w[ok], c[ok], p[ok])
    z["dates"] = np.unique(d[ok]).size
    z["warm_dates"] = np.unique(d[ok & w]).size
    z["unknown_dates"] = np.unique(d[ok & ~c & ~w]).size
    z["timing"] = timing(w[active], c[active], p[active])
    z["paired"] = {k: ranges(w[ok], c[ok], p[ok], v[ok], d[ok]) for k, v in ref.items()}
    return z
