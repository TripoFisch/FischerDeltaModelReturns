"""Paired errors, thermal context, historical intervals and threshold support."""

import numpy as np
from hp_measures import event, longest, metric

from ox_map import SITES
from ox_models import saturated

LIMITS = {"fish": 6.0, "screen8": 8.0, "screen95": 9.5, "ninety": None}


def daily(z):
    return z.reshape(*z.shape[:-1], 14, 24)


def means(v, valid):
    ok = daily(valid)
    a = np.where(ok, daily(v), 0.0).sum(-1)
    return np.divide(a, ok.sum(-1), out=np.full_like(a, np.nan), where=ok.sum(-1) >= 18)


def summarize(obs, pred, flag):
    v = np.isfinite(obs)
    good = v & ~flag
    assert np.all(np.isfinite(pred))
    e = pred - obs
    w = means(e, v)
    return {
        "hourly": metric(e, v),
        "clean_hourly": metric(e, good),
        "first": metric(e[..., :24], v[..., :24]),
        "second": metric(e[..., 24:48], v[..., 24:48]),
        "later": metric(e[..., 48:], v[..., 48:]),
        "hour14": metric(e[..., -24:], v[..., -24:]),
        "daily": metric(w, np.isfinite(w)),
        "clean_daily": metric(w, daily(good).all(-1)),
        "day14": metric(w[..., -1], np.isfinite(w[..., -1])),
    }


def chart(obs, pred, flag):
    return {
        k: summarize(obs[:, i], pred[:, i], flag[:, i]) for i, k in enumerate(SITES)
    } | {"all": summarize(obs, pred, flag)}


def screen(y, t, p, h, q, times):
    v = np.isfinite(y + t)
    valid = v & ~q
    ok = daily(valid).all(-1)
    complete = valid.all(-1)
    out = {}
    for key, c in LIMITS.items():
        z = y - (c if c else 0.9 * saturated(t))
        u = p - (c if c else 0.9 * saturated(h))
        a = means(z, v)
        b = means(u, v)
        n = np.isfinite(a)
        actual = daily(z < 0).sum(-1)
        issued = daily(u < 0).sum(-1)
        stable = ok & ~np.isin(actual, [5, 6])
        exposed = ok & (actual >= 6)
        run = longest(u < 0) - longest(z < 0)
        dates = daily(times)[:, :, -1]
        when = np.unique(dates[exposed])
        seen = np.unique(dates[exposed & (issued >= 6)])
        out[key] = {
            "hourly": event(u < 0, z < 0, v),
            "daily": event(b < 0, a < 0, n),
            "clean_daily": event(b < 0, a < 0, ok),
            "clear": event(b < 0, a < 0, ok & (abs(a) > 0.3)),
            "six": event(issued >= 6, actual >= 6, ok),
            "stable": event(issued >= 6, actual >= 6, stable),
            "duration_hours": metric(issued - actual, ok),
            "longest_run": metric(run, complete),
            "distinct_six": len(when),
            "any_warning": len(seen),
            "distinct_supported": len(np.unique(dates[ok])),
        }
    return out


def alarm_table(target, oxygen, temp):
    return {
        k: screen(
            target["oxygen"][:, i],
            target["temp"][:, i],
            oxygen[:, i],
            temp[:, i],
            target["flag"][:, i],
            target["time"],
        )
        for i, k in enumerate(SITES)
    }


def bounds(obs, pred):
    v = np.isfinite(obs)
    residual = means(obs - pred, v)
    return {
        "limits": np.nanquantile(residual, [0.1, 0.9], axis=0).tolist(),
        "counts": np.isfinite(residual).sum(0).tolist(),
    }


def coverage(obs, pred, band):
    v = np.isfinite(obs)
    e = means(obs - pred, v)
    low, high = np.array(band["limits"])
    ok = np.isfinite(e) & (np.array(band["counts"]) >= 8)
    outside = np.maximum(0, low - e) + np.maximum(0, e - high)
    width = np.broadcast_to(high - low, e.shape)
    score = width + 10 * outside

    def line(i, tail):
        keep = ok[:, i, tail]
        if not keep.any():
            return None
        return {
            "n": keep.sum(),
            "coverage": (outside[:, i, tail][keep] == 0).mean(),
            "width": width[:, i, tail][keep].mean(),
            "interval_score": score[:, i, tail][keep].mean(),
        }

    return {
        k: {"all": line(i, slice(None)), "day14": line(i, -1)}
        for i, k in enumerate(SITES)
    }


def gate(table, key, alarms=None):
    failed = []
    unknown = []
    for s in SITES:
        for ref in ("mean", "hold"):
            ours = table[key][s]
            baseline = table[ref][s]
            for lead in (
                "hourly",
                "daily",
                "day14",
                "hour14",
                "clean_hourly",
                "clean_daily",
            ):
                a, b = ours[lead], baseline[lead]
                if a is None or b is None:
                    unknown.append([s, ref, lead])
                    continue
                assert a["n"] == b["n"]
                for metric_name in ("rmse", "mae"):
                    if a[metric_name] >= b[metric_name]:
                        failed.append([s, ref, lead, metric_name])
            if alarms is None:
                continue
            for name in LIMITS:
                for freq in ("hourly", "daily", "six"):
                    x = alarms[key][s][name][freq]
                    y = alarms[ref][s][name][freq]
                    if not x or not y:
                        unknown.append([s, ref, name, freq])
                        continue
                    assert x["observed"] == y["observed"] and x["n"] == y["n"]
                    if x["observed"] in (0, x["n"]):
                        unknown.append([s, ref, name, freq])
                    for k in ("miss", "false"):
                        if x[k] > y[k]:
                            failed.append([s, ref, name, freq, k])
    return {
        "failures": failed,
        "incomplete": unknown,
        "passed": not failed and not unknown,
    }
