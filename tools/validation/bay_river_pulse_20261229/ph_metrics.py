"""Common-hour errors. Separate within-window high-flow timing from misses."""

from __future__ import annotations

import numpy as np

from ph_sources import SITES, pars


def valid(y):
    # Mask gauge failures before any method is compared.
    return np.isfinite(y).all(axis=2)


def rms(x):
    return np.sqrt(np.mean(x * x))


def points(names):
    return {str(i): n for i, n in enumerate(names)}


def pair(y, z):
    v = valid(y)
    diff = z[v] - y[v]
    assert diff.size and np.isfinite(diff).all()
    return {
        "n_hours_per_gauge": len(diff),
        "all": [rms(diff), np.mean(abs(diff)), np.mean(diff)],
        **{
            s: [rms(e), np.mean(abs(e)), np.mean(e)]
            for s, e in zip(SITES[1:3], diff.T, strict=True)
        },
    }


def high(y, z):
    # Earliest maximum on the same common hours in the entire comparison
    # window, conditional on the observed crossing the historical threshold.
    v = valid(y)
    out = {}
    for j, s in enumerate(SITES[1:3]):
        threshold = pars()["historical"]["q95"][j + 1]
        yt, zt = y[:, :, j], z[:, :, j]
        hit = (yt >= threshold) & v
        predict = (zt >= threshold) & v
        peaks = []
        for a, b, k in zip(yt, zt, v, strict=True):
            u = np.flatnonzero(k)
            if not len(u) or a[u].max() < threshold:
                peaks.append(None)
                continue
            i = int(u[np.argmax(a[u])])
            h = int(u[np.argmax(b[u])])
            peaks.append(
                [
                    i,
                    h,
                    a[i],
                    b[h],
                    h - i,
                    b[h] - a[i],
                    bool(i in (u[0], u[-1]) or h in (u[0], u[-1])),
                ]
            )
        subset = [r for r in peaks if r is not None]
        out[s] = {
            "threshold": threshold,
            "n_observed": int(hit.sum()),
            "miss_hours": int((hit & ~predict).sum()),
            "false_hours": int((predict & ~hit).sum()),
            "rmse_high": rms(zt[hit] - yt[hit]) if hit.any() else None,
            "mean_abs_peak_hours": np.mean([abs(r[4]) for r in subset])
            if subset
            else None,
            "peaks": peaks,
        }
    return out


def shifts(y, z):
    # Calculate changes only where both endpoints are present.
    return pair(y[:, 6:] - y[:, :-6], z[:, 6:] - z[:, :-6])


def summarize(y, z):
    return {"level": pair(y, z), "change6h": shifts(y, z), "high": high(y, z)}


def details(y, z):
    a = summarize(y, z)
    a["issues"] = [pair(y[i : i + 1], z[i : i + 1]) for i in range(len(y))]
    leads = []
    days = []
    for j in range(0, y.shape[1], 24):
        yt = y[:, j : j + 24].copy()
        zt = z[:, j : j + 24]
        leads.append(pair(yt, zt))
        v = valid(yt)
        ok = v.sum(1) >= 18

        def daily(arr, v=v, ok=ok):
            s = np.where(v[:, :, None], arr, 0).sum(1, keepdims=True)
            return s[ok] / v[ok].sum(axis=1)[:, None, None]

        days.append(pair(daily(yt), daily(zt)) if ok.any() else None)
    a["leads"] = leads
    a["daily_means"] = days
    return a


def stress(y, z, b):
    # Keep identical interior hours across all five perturbations.
    v = valid(y)
    inside = v[:, :-2] & v[:, 1:-1] & v[:, 2:]
    x = z[:, 1:-1][inside]
    base = b[:, 1:-1][inside]
    central = y[:, 1:-1][inside]

    def metric(t):
        return [
            rms(base - t) - rms(x - t),
            *[
                rms(f - o) - rms(m - o)
                for f, m, o in zip(base.T, x.T, t.T, strict=True)
            ],
        ]

    return {
        "n": len(x),
        "central": metric(central),
        "early": metric(y[:, :-2][inside]),
        "late": metric(y[:, 2:][inside]),
        "low": metric(0.95 * central),
        "high": metric(1.05 * central),
    }


def boot(y, z, b, indices):
    assert len(y) == 1
    v = valid(y)[0]

    def stats(arr):
        err = np.where(v[:, None], arr[0] - y[0], 0)
        squared = np.column_stack([np.mean(err**2, axis=1), err**2])
        # Sum per-hour errors over each seven-day block.
        starts = indices.ravel()
        c = np.cumsum(np.vstack([np.zeros(4), np.column_stack([v, squared])]), axis=0)
        block = (c[starts + 168] - c[starts]).reshape(*indices.shape, 4).sum(1)
        return np.sqrt(block[:, 1:] / block[:, 0, None])

    delta = stats(b) - stats(z)
    return np.quantile(delta, [0.025, 0.5, 0.975], axis=0).tolist()


def leave_one(y, z, b):
    score = []
    for i in range(len(y)):
        m = np.arange(len(y)) != i
        one = pair(y[m], z[m])
        ref = pair(y[m], b[m])
        score.append([ref[k][0] - one[k][0] for k in ("all", "COL", "WLK")])
    return score


def superior(report, trial, control):
    t = report[trial]
    c = report[control]
    out = {}
    for key in SITES[1:3]:
        u = t["high"][key]["mean_abs_peak_hours"]
        v = c["high"][key]["mean_abs_peak_hours"]
        out[key] = (
            all(t["level"][key][k] < c["level"][key][k] for k in (0, 1))
            and u is not None
            and v is not None
            and u <= v
        )
    return out


def gains(d):
    return all(min(v) > 0 for k, v in d.items() if k != "n")
