"""Thresholds, durations, probability and earlier-year forecast errors."""

import numpy as np
from prepare_spawn import times

from mt_compare import LEADS, RIVERS, TESTS, all_rows, equal, mixed, rates
from mt_data import SITES, read, save


def quant(a):
    v = a[np.isfinite(a)]
    if len(v):
        return float(np.quantile(v, 0.8, method="higher"))
    return np.nan


def bounds(resid):
    # Earlier residuals only. All widths are symmetric around each estimate.
    gauge = np.empty((9, 8))
    paths = np.empty_like(gauge)
    grouped = np.empty_like(gauge)
    for i, v in enumerate(resid.transpose(1, 0, 2)):
        for j in range(8):
            gauge[i, j] = quant(abs(v[:, j]))
        paths[i] = quant(abs(v).max(-1))
    for sites in RIVERS:
        for j in range(8):
            grouped[sites, j] = quant(abs(resid[:, sites, j]))
    return {"gauge": gauge, "river": grouped, "path": paths}


def stats(resid, width):
    w = np.broadcast_to(width, resid.shape)
    ok = np.isfinite(resid) & np.isfinite(w)
    complete = ok.all(-1)
    hit = abs(resid) <= w
    n = ok.sum()
    return {
        "n": n,
        "covered": (ok & hit).sum(),
        "fraction": hit[ok].mean() if n else None,
        "full_width": 2 * w[ok].mean() if n else None,
        "paths": complete.sum(),
        "paths_hit": (complete & hit.all(-1)).sum(),
    }


def coverage(resid, w):
    return {
        "all": stats(resid, w),
        "day14": stats(resid[..., -1:], w[:, -1:]),
        "by_site": {s: stats(resid[:, i], w[i]) for i, s in enumerate(SITES)},
        "by_site14": {
            s: stats(resid[:, i, -1:], w[i, -1:]) for i, s in enumerate(SITES)
        },
        "by_lead": {
            int(k): stats(resid[..., i : i + 1], w[:, i : i + 1])
            for i, k in enumerate(LEADS)
        },
    }


def calls(a, b, ok):
    return {
        "n": ok.sum(),
        "hit": (a & b & ok).sum(),
        "miss": (a & ~b & ok).sum(),
        "false": (~a & b & ok).sum(),
        "quiet": (~a & ~b & ok).sum(),
    }


def test(target, pred, d, limit, resid):
    ok = np.isfinite(target) & np.isfinite(pred)
    event = target > limit
    forecast = pred > limit
    complete = ok.all(-1)
    joint = complete & event.any(-1) & forecast.any(-1)
    first = np.argmax(forecast, -1) - np.argmax(event, -1)
    length = forecast.sum(-1) - event.sum(-1)
    excess = np.maximum(pred - limit, 0) - np.maximum(target - limit, 0)
    # Produce probabilities from earlier errors with matching gauge and lead.
    probability = np.full(pred.shape, np.nan)
    for j in range(8):
        e = resid[:, j]
        e = e[np.isfinite(e)]
        if e.size:
            probability[:, j] = (pred[:, j, None] + e > limit).mean(-1)
    both = ok & np.isfinite(probability)

    def brier(p):
        return (
            np.mean((event[both].astype(float) - p[both]) ** 2) if both.any() else None
        )

    return {
        "table": calls(event, forecast, ok),
        "day14": calls(event[:, -1], forecast[:, -1], ok[:, -1]),
        "days": len(np.unique(d[ok])),
        "warm_days": len(np.unique(d[event & ok])),
        "any": calls(event.any(-1), forecast.any(-1), complete),
        "first_error_days": rates(first[joint]),
        "duration_days": rates(length[complete]),
        "degree_error": rates(excess[ok]),
        "probability_n": both.sum(),
        "brier": brier(probability),
        "binary": brier(forecast),
    }


def measure(y, t, p, earlier):
    answer = {}
    days = times(y)[:, None] + 86400 * LEADS
    for key, (i, f, when) in TESTS.items():
        ix = {"all": slice(None), "spring": slice(None, 22), "july": slice(22, None)}[
            when
        ]
        threshold = (f - 32) * 5 / 9
        result = {
            k: test(t[ix, i], v[ix, i], days[ix], threshold, earlier[k][:, i])
            for k, v in p.items()
        }
        answer[key] = {
            "site": SITES[i],
            "season": when,
            "fahrenheit": f,
            "scores": result,
        }
    return answer


def residuals(t, p):
    return {k: np.where(mixed(t, p), t - v, np.nan) for k, v in p.items()}


def main():
    key = read("chosen")["choice"]
    _, t, _, _, p = all_rows(2023, key)
    first = residuals(t, p)
    bands = {k: bounds(v) for k, v in first.items()}
    save(
        "ranges",
        {
            "choice": key,
            "widths": {
                k: {j: np.where(np.isfinite(a), a, None) for j, a in row.items()}
                for k, row in bands.items()
            },
        },
    )
    for y in (2024, 2026):
        _, target, quality, _, pred = all_rows(y, key)
        e = residuals(target, pred)
        scores = {
            k: {name: coverage(e[k], w) for name, w in options.items()}
            for k, options in bands.items()
        }
        save(f"intervals-{y}", scores)
        observations = {
            k: {
                "scores": {n: equal(delta) for n, delta in residuals(t, pred).items()},
                "screens": measure(y, t, pred, first),
            }
            for k, t in quality.items()
        }
        save(f"screens-{y}", observations)
        print(
            y,
            {
                k: {j: z["day14"]["fraction"] for j, z in v.items()}
                for k, v in scores.items()
            },
        )


if __name__ == "__main__":
    main()
