"""Diagnostic only. Deliberately use later air proxies to bound one error source.

This module has no predictor API. Nothing reads its outputs to produce a
forecast. The next available air proxy is NOT an observed air temperature.
"""

import numpy as np

from archive_hw import EPISODES, LEAD, paired, save, scenarios, scores
from heat_age import apply, heat, smooth


def budget(z):
    # Error(air)^2 = error(seasonal)^2 + 2*e*d + d^2
    # for a weather increment d relative to seasonal.
    q = z[np.isfinite(z).all(-1)]
    if not len(q):
        return None
    base, old, weather, proxy = q.T
    d = weather - base
    cov = 2 * np.mean(base * d)
    power = np.mean(d * d)
    np.testing.assert_allclose(
        np.mean(weather**2), np.mean(base**2) + cov + power, rtol=0, atol=1e-12
    )
    return {
        "seasonal": scores(base),
        "short": scores(old),
        "smoothed": scores(weather),
        "later_air_diagnostic": scores(proxy),
        "mean_adjustment": d.mean(),
        "cross": cov,
        "energy": power,
    }


def matched(year, x):
    # Compare only complete 14-day weather sequences. Restrict both sides
    # to the same origins. The last 14 forecasts have no complete proxy.
    n = len(x["met"]) - 14
    obs = x["met"][:, 0]
    current = x["met"][:, 1:]
    proxy = current.copy()
    proxy[:n] = np.lib.stride_tricks.sliding_window_view(obs[1:], 14)
    pulse = heat(smooth(proxy) - smooth(current), x)
    mu = x["alpha"][None, :, None, None] ** LEAD.reshape(14, 24)
    alt = apply(x, 0.5 * mu * pulse)
    err = paired(alt, x["truth"])
    series = np.concatenate([x["error"][..., -3:], err[..., None]], axis=-1)[:n]
    groups = {}
    for g in ("rivers", "interior"):
        ix = x[g]
        record = groups[g] = {}
        sub = series[:, ix]
        spans = {"all": slice(None)}
        if year in EPISODES:
            spans["event"] = slice(EPISODES[year], EPISODES[year] + 14)
        for label, span in spans.items():
            z = sub[span]
            w = current[:n][span] - proxy[:n][span]
            record[label] = {
                "whole": budget(z),
                "by_lead": [budget(z[:, :, d]) for d in range(14)],
                "by_gauge": {s: budget(z[:, j]) for j, s in enumerate(x["names"][ix])},
                "air_difference": scores(w),
                "air_days": [scores(col) for col in w.T],
            }
            if label == "event":
                print(
                    year,
                    g,
                    [
                        (k, round(a["bias"], 3), round(a["rmse"], 3))
                        for k, a in record[label]["whole"].items()
                        if isinstance(a, dict)
                    ],
                )
    return groups


if __name__ == "__main__":
    save(
        "hindcast-air.json",
        {str(y): matched(y, x) for y, s, x in scenarios() if s == "summer"},
    )
