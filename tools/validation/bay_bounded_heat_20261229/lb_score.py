"""Quantify only warm outcomes established by direct historical readings."""

import numpy as np
from mt_predict import week

from lb_data import TG, YEARS, check, read, save, signals
from lb_limits import check_small, evidence, observed

INDICES = {
    "adult": (5, 68, slice(0, 22)),
    "rearing": (5, 64, slice(0, 22)),
    "holding": (5, 61, slice(None)),
    "gridley": (7, 64, slice(22, None)),
}
VARIANTS = ("primary", "hour", "remove", "clean", "dense", "clock", "cold", "hot")
METHODS = ("blend", "week", "median", "upper", "trend", "weather", "storage")


def estimates(d, x, p):
    count = np.isfinite(d).sum(-1)
    ready = (count >= 72).all(-1) & p["ready"]
    max_obs = np.where(np.isfinite(d), d, -np.inf).max(-1)
    peaks = np.where(ready[..., None], max_obs, np.nan)
    average = np.nansum(d, -1) / np.maximum(1, count)
    amp = peaks - average
    base = p["t_branch_blend"]
    median = np.median(amp, axis=-1, keepdims=True)
    trend = amp[..., -3:].mean(-1) - amp[..., :3].mean(-1)
    change = (average[..., -3:].mean(-1) - average[..., :3].mean(-1)).clip(0, 0.8)
    high = np.quantile(amp, 0.75, axis=-1, keepdims=True)
    warm = np.where((trend > 0)[..., None], high, median)
    air = x["met"].mean(-1)
    hotter = air[:, 1:] > air[:, :1]
    lead = np.arange(1, 15)
    tail = 0.5 * change[..., None] * np.exp(-lead / 3)
    anomaly = (average[..., -1:] - base[..., :1]).clip(0, 1.0)
    memory = np.exp(-np.cumsum(np.where(hotter, 1 / 7, 1 / 2), axis=1))[:, None, :]
    blend = p["hour_cycle_branch_blend"].max(-1)
    old = np.broadcast_to(peaks.mean(-1, keepdims=True), base.shape)
    result = {
        "blend": blend,
        "week": old,
        "median": base + median,
        "upper": base + warm,
        "trend": base + median + tail,
        "weather": base + median + tail * hotter[:, None],
        "storage": base + warm + anomaly * memory,
    }
    return {k: week(np.where(ready[..., None], v, np.nan)) for k, v in result.items()}


def issue(y):
    t, d, clock, flags, x, p = signals(y)
    i = np.searchsorted(t, x["time"])
    old = i[:, None] + np.arange(-6, 1)
    future = i[:, None] + np.arange(1, 15)
    np.testing.assert_array_equal(t[i], x["time"])
    assert np.all(t[old] <= x["time"][:, None]) and np.all(
        t[future] > x["time"][:, None]
    )
    history = d[old].transpose(0, 2, 1, 3)
    forecasts = estimates(history, x, p)
    for j, index in enumerate(i):
        masked = d.copy()
        masked[index + 1 :] = np.nan
        trial = estimates(
            masked[old[j : j + 1]].transpose(0, 2, 1, 3),
            {"met": x["met"][j : j + 1]},
            {k: v[j : j + 1] for k, v in p.items()},
        )
        for k in METHODS:
            np.testing.assert_array_equal(trial[k][0], forecasts[k][j])

    def next_days(a):
        return a[future].transpose(0, 2, 1, 3)

    later = {
        "base": next_days(d),
        "clock": next_days(clock),
        "clean": next_days(np.where(flags, np.nan, d)),
    }
    return forecasts, later, t[future][:, 6:], np.isfinite(history).all((-2, -1)), p


def spread(e):
    return {
        "n": e.size,
        "avg": e.mean() if len(e) else None,
        "quantiles": np.quantile(e, [0, 0.25, 0.5, 0.75, 1]) if len(e) else None,
        "over03": (e > 0.3 + 1e-10).sum(),
        "over1": (e > 1 + 1e-10).sum(),
    }


def deficit(ok, hot, t, obs, f, base, limit):
    miss = ok & hot & (f <= limit + 1e-10)
    week_mean = week(obs.mean(-1))
    full = miss & np.isfinite(week_mean)
    e = week_mean - base
    delta = t - f
    extra = delta - e
    np.testing.assert_allclose((e + extra)[full], delta[full], atol=1e-10)
    return {
        "at_least": spread(delta[miss]),
        "excess": spread(t[miss] - limit),
        "full_measured_mean": spread(e[full]),
        "full_peak_over_mean": spread(extra[full]),
    }


def study(y):
    check()
    pred, obs, dates, prior, p = issue(y)
    tables = {}
    for name, (i, fh, ix) in INDICES.items():
        f = {k: v[ix, i] for k, v in pred.items()}
        ok = np.isfinite(np.stack(list(f.values()))).all(0)
        complete = ok & prior[ix, i, None]
        criterion = (fh - 32) * 5 / 9
        days = dates[ix]
        previous = (
            read(f"weeks-{y}", TG)["thresholds"]["both"]["base"]["median"]
            if name == "adult"
            else None
        )
        table = {}
        for case in VARIANTS if name == "adult" else ("primary",):
            seq = obs.get(case, obs["base"])[ix, i]
            w, c, t, _ = observed(seq, criterion, case)
            decision = {k: v > criterion + 1e-10 for k, v in f.items()}
            ref = {k: decision[k] for k in ("blend", "week")}
            scores = {}
            for k, v in decision.items():
                main = evidence(ok, days, w, c, v, ref)
                if case == "primary":
                    main["day14"] = evidence(
                        ok[:, -1:],
                        days[:, -1:],
                        w[:, -1:],
                        c[:, -1:],
                        v[:, -1:],
                        {n: a[:, -1:] for n, a in ref.items()},
                    )
                    main["complete_history"] = evidence(complete, days, w, c, v, ref)
                    if name == "adult" and k != "week":
                        main["deficit"] = deficit(
                            ok,
                            w,
                            t,
                            seq,
                            f[k],
                            week(p["t_branch_blend"][ix, i]),
                            criterion,
                        )
                scores[k] = main
            table[case] = scores
        tables[name] = {
            "threshold_f": fh,
            "available": ok.size,
            "prior_sensitivity": previous,
            "tests": table,
        }
    spine = tables["adult"]["tests"]["primary"]
    print(
        y,
        {
            k: [z["n"], z["warm"], z["unknown"], z["miss"], z["false"]]
            for k, z in spine.items()
        },
    )
    save(f"scores-{y}", {"masked": 39, "sites": tables})


if __name__ == "__main__":
    print("Enumerations", check_small())
    for year in YEARS:
        study(year)
