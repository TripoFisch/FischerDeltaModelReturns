"""Exact-clock assessment, plus a separate legacy interpolation audit."""

import numpy as np

from zeedata import BOUT, TARGETS, calendar, utc


def metrics(times, obs, model, mask, peaks=False):
    z = obs[mask]
    if not z.size:
        return {"n": 0}
    x = model[mask]
    assert np.isfinite(x).all() and np.isfinite(z).all()
    e = x - z
    stats = {
        "n": z.size,
        "bias": e.mean(),
        "mae": abs(e).mean(),
        "rmse": np.sqrt((e**2).mean()),
        "centered": e.std(),
    }
    if peaks:
        for mode, choose in [("high", np.argmax), ("low", np.argmin)]:
            i, j = choose(z), choose(x)
            a, b = times[mask][[i, j]]
            stats[mode] = {
                "measured_m": z[i],
                "model_m": x[j],
                "observed_at": utc(a),
                "modeled_at": utc(b),
                "delta_minutes": (b - a) / 60,
                "error_m": x[j] - z[i],
                "error_at_measured_peak_m": x[i] - z[i],
            }
    return stats


def panels(period, streams, sim, site):
    _start, score, end = calendar(period)
    t = sim["times"]
    f, z, good = streams[site]
    b, x, ok = streams[BOUT]
    # The incoming data were checked for exactly 600 s between readings.
    # The target interpolation is *only* for reproducing the old scores.
    assert np.all(np.diff(f) == 600) and np.all(np.diff(b) == 600)
    o = np.interp(t, f, z, left=np.nan, right=np.nan)
    sea = np.interp(t, b, x, left=np.nan, right=np.nan)
    ii = np.searchsorted(f, t).clip(max=len(f) - 1)
    jj = np.searchsorted(b, t).clip(max=len(b) - 1)
    eligible = (t >= score) & (t <= end)
    target = eligible & (t == f[ii])
    exact = target & (t == b[jj])
    normal = exact & ok[jj] & good[ii]
    warmed = exact & (t >= b[0] + 48 * 3600)
    delta = x[jj] - x[np.maximum(jj - 1, 0)]
    known = exact & (jj > 0)
    masks = {
        "interpolated_prior": eligible & np.isfinite(o),
        "target_exact": target,
        "paired": exact,
        "both_00": normal,
        "after_48h_exterior": warmed,
        "first_half": exact & (2 * t < score + end),
        "second_half": exact & (2 * t >= score + end),
        "rising_exterior": known & (delta > 0),
        "falling_exterior": known & (delta < 0),
        "level_exterior": known & (delta == 0),
    }
    if period == "pia":
        # Original stage-triggered shutdown. Fixed clock even if settings change.
        from extract import stamp

        closed = (t >= stamp("2023-12-21T19:20")) & (t <= stamp("2023-12-22T00:45"))
        masks.update({"control_shut": exact & closed, "control_open": exact & ~closed})
    return t, o, sea, masks, (end - score) // 600 + 1


def assess(period, streams, sim, external=False):
    scores = {}
    for site in TARGETS:
        t, o, sea, masks, expected = panels(period, streams, sim, site)
        x = sea if external else sim["stages"][site]
        s = {
            k: metrics(t, o, x, m, k in ("paired", "both_00"))
            for k, m in masks.items()
            if not external or k not in ("interpolated_prior", "target_exact")
        }
        count = s["paired"]["n"]
        assert all(v["n"] > 0 for v in s.values())
        s.update(expected_10min=expected, coverage=count / expected)
        scores[site] = s
    means = {
        k: float(np.mean([scores[s][k]["rmse"] for s in TARGETS]))
        for k in masks
        if k in scores[TARGETS[0]]
    }
    return {
        "stations": scores,
        "mean_rmse": means,
        "minimum_coverage": min(scores[s]["coverage"] for s in TARGETS),
    }


def check_baseline(period, scores, info, old):
    if period == "continuous":
        return
    p = old[period + "_stage"]
    for site in TARGETS:
        stats = scores["stations"][site]["interpolated_prior"]
        assert p[site]["n"] == stats["n"], (p[site], stats)
        assert abs(stats["rmse"] - p[site]["rmse"]) < 1e-4, (p[site], stats)
    assert p["closed_steps"] == info["closed_steps"]
    assert p["closures"] == info["starts"]
    assert p["max_abs_q_closed"] == info["max_abs_flow_shut_m3s"]
