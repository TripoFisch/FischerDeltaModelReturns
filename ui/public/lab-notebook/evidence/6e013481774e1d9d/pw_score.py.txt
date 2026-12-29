"""Paired launch checks. Hours and overlapping starts are never independent."""

from __future__ import annotations

import numpy as np

from pw_models import CONTROLS

Q = ("T", "O")
MECHANISM = "shear_anchor"


def summary(a):
    e = a[np.isfinite(a)]
    if not len(e):
        return {"n": 0}
    return {
        "n": len(e),
        "bias": e.mean(),
        "mae": np.abs(e).mean(),
        "rmse": np.sqrt(np.mean(e**2)),
        "p90": np.quantile(np.abs(e), 0.90),
    }


def day(z):
    a = z.reshape(len(z), 14, 24)
    n = np.isfinite(a).sum(axis=-1)
    return np.where(n >= 18, np.nansum(a, axis=-1) / np.maximum(n, 1), np.nan)


def timing(e):
    daily = day(e)
    windows = {
        "hour": e,
        "first": e[:, :6],
        "second": e[:, 6:12],
        "short": e[:, :12],
        "late": e[:, 12:24],
        "daily": daily,
        "start": daily[:, 0],
        "week": daily[:, 1:7],
        "second_week": daily[:, 7:],
        "day14": daily[:, -1],
    }
    return {k: summary(v) for k, v in windows.items()}


def comparison(forecast, target):
    return {
        q: {k: timing(y - target[:, 0, i]) for k, y in forecast[q].items()}
        for i, q in enumerate(Q)
    }


def pick(record):
    def ranking(q, key):
        results = record[q][key]["short"]
        assert results["n"] > 0
        return results["rmse"], results["mae"], key

    return {q: min(record[q], key=lambda key, q=q: ranking(q, key)) for q in Q}


def subset(full, chosen):
    outputs = {}
    for q in Q:
        names = [*CONTROLS, MECHANISM, chosen[q]]
        outputs[q] = {k: full[q][k] for k in names}
    return outputs


def assess(record, chosen):
    out = {}
    for q in Q:
        failed = []
        missing = []
        for window in ("first", "second", "daily", "day14"):
            obs = record[q][chosen[q]][window]
            for baseline in CONTROLS:
                earlier = record[q][baseline][window]
                assert earlier["n"] == obs["n"]
                if not obs["n"]:
                    missing.append(window + "/" + baseline)
                    continue
                for metric in ("mae", "rmse"):
                    if obs[metric] >= earlier[metric] - 1.0e-9:
                        failed.append(window + "/" + baseline + "/" + metric)
        out[q] = {
            "failed": failed,
            "missing": missing,
            "short_better": not any(
                s.startswith(("first/", "second/")) for s in failed + missing
            ),
            "advance": not failed and not missing,
        }
    return out


def bands(projected, actual):
    out = {}
    for i, q in enumerate(Q):
        out[q] = {}
        for k, z in projected[q].items():
            e = day(actual[:, 0, i] - z)
            intervals = []
            for a in e.T:
                v = a[np.isfinite(a)]
                intervals.append(
                    np.quantile(v, [0.1, 0.9]).tolist() if len(v) >= 8 else None
                )
            out[q][k] = intervals
    return out


def interval_score(e, limits):
    z = []
    counts = np.zeros(14, int)
    for i, lim in enumerate(limits):
        if not lim:
            continue
        lo, hi = lim
        a = e[:, i]
        values = a[np.isfinite(a)]
        counts[i] = len(values)
        for v in values:
            loss = hi - lo + 10 * max(0, v - hi, lo - v)
            z.append((i, lo <= v <= hi, hi - lo, loss, v < lo, v > hi))

    def report(rows):
        if not rows:
            return {"n": 0}
        mean = np.mean(rows, axis=0)
        return {
            "n": len(rows),
            "coverage": mean[1],
            "width": mean[2],
            "loss": mean[3],
            "below": mean[4],
            "above": mean[5],
        }

    return {
        "n_each_day": counts.tolist(),
        "all": report(z),
        "day14": report([r for r in z if r[0] == 13]),
    }


def coverage(projected, actual, limits):
    return {
        q: {
            k: interval_score(day(actual[:, 0, i] - v), limits[q][k])
            for k, v in projected[q].items()
        }
        for i, q in enumerate(Q)
    }


def alerts(temp, oxy):
    return {
        "warm16": temp >= 16.0,
        "warm18": temp >= 18.0,
        "low6": oxy < 6.0,
        "low9_5": oxy < 9.5,
        "combined": (temp >= 16.0) & (oxy < 9.5),
    }


def warning(events, truth):
    return {
        "n": truth.size,
        "observed": truth.sum(),
        "predicted": events.sum(),
        "miss": (truth & ~events).sum(),
        "false": (events & ~truth).sum(),
        "hit": (events & truth).sum(),
        "correct_clear": (~events & ~truth).sum(),
    }


def maximum_run(a):
    # Return the longest consecutive interval with the condition.
    n = len(a)
    longest = np.zeros(n, int)
    current = np.zeros(n, int)
    for h in a.T:
        current = np.where(h, current + 1, 0)
        longest = np.maximum(current, longest)
    return longest


def events(forecast, actual, times, chosen):
    t = actual[:, 0, 0].reshape(len(actual), 14, 24)
    d = actual[:, 0, 1].reshape(len(actual), 14, 24)
    valid = np.isfinite(t + d).all(axis=-1)
    stamp = times.reshape(len(actual), 14, 24)[:, :, 0][valid]
    truth = alerts(t[valid], d[valid])
    low = alerts(t[valid] - 0.3, d[valid] + 0.3)
    high = alerts(t[valid] + 0.3, d[valid] - 0.3)
    methods = {k: {"T": k, "O": k} for k in (*CONTROLS, MECHANISM)}
    methods["chosen"] = chosen
    doc = {}
    for name, keys in methods.items():
        est = alerts(
            *(forecast[q][keys[q]].reshape(len(actual), 14, 24)[valid] for q in Q)
        )
        rows = {}
        for tag, p in est.items():
            r = truth[tag]
            x = p.sum(axis=1)
            y = r.sum(axis=1)
            stable = (low[tag].sum(axis=1) >= 6) == (high[tag].sum(axis=1) >= 6)
            pred = x >= 6
            obs = y >= 6
            longest = maximum_run(p)
            confirmed = maximum_run(r)
            rows[tag] = {
                "day": warning(pred, obs),
                "hour": warning(p, r),
                "stable": warning(pred[stable], obs[stable]),
                "persistent": warning(longest >= 6, confirmed >= 6),
                "duration_h": summary(x - y),
                "longest_h": summary(longest - confirmed),
                "verified_days": len(np.unique(stamp[obs])),
                "any_warning": len(np.unique(stamp[obs & pred])),
                "false_days": len(np.unique(stamp[~obs & pred])),
            }
        doc[name] = rows
    return doc


def safeguards(report):
    misses = []
    unknown = []
    for key, entry in report["chosen"].items():
        for check in ("day", "persistent", "stable"):
            a = entry[check]
            if not (0 < a["observed"] < a["n"]):
                unknown.append(key + "/" + check)
            for base in CONTROLS:
                b = report[base][key][check]
                for item in ("miss", "false"):
                    if a[item] > b[item]:
                        misses.append(key + "/" + check + "/" + base + "/" + item)
    return {"failures": misses, "no_comparison": unknown}
