"""Identical launch support and explicit warm-water event errors."""

import numpy as np
from evaluate_spawn import predict_all
from prepare_spawn import sample as original_inputs

from feather_data import EARLY, SITES
from feather_inputs import BIO, DAY, read
from flow_feather import (
    ANCHOR,
    ARRIVAL,
    CARRY,
    PROFILE,
    STORAGE,
    air_paths,
    anchored,
    arrival,
    coefficients,
    cycles,
    reservoir,
)


def errors(z):
    v = z[np.isfinite(z)]
    if not len(v):
        return None
    return {
        "n": len(v),
        "bias": np.mean(v),
        "mae": np.mean(abs(v)),
        "rmse": np.sqrt(np.mean(v * v)),
        "p90": np.quantile(abs(v), 0.9),
    }


def point(q, y):
    diff = q - y
    return {
        "all": errors(diff),
        "week2": errors(diff[:, 7:]),
        "day14": errors(diff[:, 13:]),
    }


def mask(y, k):
    return y if k == "all" else y[:, :, SITES.index(k)]


def grouped(q, y):
    return {key: point(mask(q, key), mask(y, key)) for key in ("all", *SITES)}


def choose(x, target):
    fit = coefficients("main")
    selected = {}
    tables = {}

    def best(key, paths, names, goal):
        common = np.isfinite(goal) & np.logical_and.reduce(
            [np.isfinite(paths[n]) for n in names]
        )
        values = {k: errors((paths[k] - goal)[common]) for k in names}
        assert all(v is not None for v in values.values())
        selected[key] = min(names, key=lambda n: values[n]["rmse"])
        tables[key] = values

    daily = air_paths(x, fit)
    best("carry", daily, CARRY, target["daily"])
    daily.update(anchored(x, fit, selected["carry"]))
    best("anchor", daily, ANCHOR, target["daily"])
    daily.update(reservoir(x, fit, daily[selected["anchor"]]))
    best("residence", daily, STORAGE, target["daily"])
    best("daily", daily, tuple(daily), target["daily"])
    main = daily[selected["daily"]]
    shapes = cycles(x, fit)
    profiles = {k: main[..., None] + p for k, p in shapes.items()}
    best("profile", profiles, PROFILE, target["observed"])
    travel = arrival(x, fit, main, shapes[selected["profile"]])
    best("timing", travel, ARRIVAL, target["observed"])
    return {"picked": selected, "on_common_support": tables}


def controls(year, case, x, obs):
    source, target = original_inputs(year, case)
    choice = read("choice", BIO)["selected"]
    temp, _flow, profiles = predict_all(source, case, choice, False)
    earlier = profiles[choice["hybrid"]].transpose(0, 2, 1, 3)
    measured = target["hourly"].transpose(0, 2, 1, 3)
    assert np.array_equal(measured[:, :, 5:], obs["observed"][:EARLY], equal_nan=True)
    assert np.array_equal(
        source["hourly"][:, 5:].transpose(0, 2, 1, 3),
        x["hours"][:EARLY, :, :4],
        equal_nan=True,
    )
    old = temp["prior"].transpose(0, 2, 1)
    daily = earlier.mean(-1)
    return {
        "older": old,
        "blend": daily,
        "profile": earlier,
        "target": target["temp"].transpose(0, 2, 1),
        "hourly": measured,
        "flow": _flow["prior"].transpose(0, 2, 1),
    }


def event(q, y, ok):
    return {
        "n": int(ok.sum()),
        "hit": int((q & y & ok).sum()),
        "miss": int((~q & y & ok).sum()),
        "false": int((q & ~y & ok).sum()),
        "quiet": int((~q & ~y & ok).sum()),
    }


def longest(h):
    run = np.zeros(h.shape[:-1], dtype=int)
    best = run.copy()
    for i in range(h.shape[-1]):
        run = (run + 1) * h[..., i]
        best = np.maximum(best, run)
    return best


def daily(q, y, c, clean=None, margin=0):
    ok = np.isfinite(y) & np.isfinite(q)
    if clean is not None:
        ok &= clean
    if margin:
        ok &= abs(y - c) > margin
    return event(q > c, y > c, ok)


def exposures(q, y, c, quality=None):
    valid = (np.isfinite(q) & np.isfinite(y)).all(-1)
    if quality is not None:
        valid &= quality
    a = q > c
    b = y > c
    p, t = a.sum(-1), b.sum(-1)
    z, u = longest(a), longest(b)
    dose = np.maximum(q - c, 0).sum(-1) - np.maximum(y - c, 0).sum(-1)
    return {
        "six": event(p >= 6, t >= 6, valid),
        "sustained": event(z >= 6, u >= 6, valid),
        "hours": errors((p - t)[valid]),
        "longest": errors((z - u)[valid]),
        "degree_hours": errors(dose[valid]),
    }


def hot(q, y, c):
    ok = np.isfinite(q) & np.isfinite(y)
    qc = (q > c).transpose(0, 2, 1)
    yc = (y > c).transpose(0, 2, 1)
    return event(longest(qc) >= 3, longest(yc) >= 3, ok.all(1))


def objective(d, h, z, c):
    observed = z["daily"]
    water = z["observed"]
    output = {}
    for site in ("all", *SITES):
        daily_q = mask(d, site)
        daily_y = mask(observed, site)
        q = mask(h, site)
        y = mask(water, site)
        clean = mask(z["clean"], site)
        output[site] = {
            "daily": daily(daily_q, daily_y, c),
            "three": hot(d, observed, c)
            if site == "all"
            else hot(daily_q[..., None], daily_y[..., None], c),
            "complete": daily(daily_q, daily_y, c, clean),
            "tight": daily(daily_q, daily_y, c, clean, 0.1),
            "outside": daily(daily_q, daily_y, c, clean, 0.3),
            "day14": daily(daily_q[:, 13:], daily_y[:, 13:], c),
            "full_hourly": exposures(q, y, c),
            "clean_hourly": exposures(q, y, c, clean),
            "last_hourly": exposures(q[:, 13:], y[:, 13:], c),
        }
    return output


def subset(obj, take):
    return {k: v[take] for k, v in obj.items()}


def quarter(obs, pred, c):
    meter = obs["observed"][:, :, 3]
    event_time = obs["event"]
    clean = (
        np.isfinite(event_time).all((2, 3))
        & ~obs["subflags"].any((2, 3))
        & obs["clean"][:, :, 3]
    )
    first = event_time.mean(-1)
    path = event_time.reshape(len(first), 14, 96)
    q = pred[:, :, 3]
    ok = clean & np.isfinite(q).all(-1)
    which = (path > c).sum(-1) >= 24
    return {
        "sampled_minus_hour_average": errors((meter - first)[ok]),
        "daily": errors((meter.mean(-1) - path.mean(-1))[ok]),
        "hourly_as_event": event((meter > c).sum(-1) >= 6, which, ok),
        "forecast_as_event": event((q > c).sum(-1) >= 6, which, ok),
        "n_clean": int(ok.sum()),
    }


def distinct(x, y):
    days = x["start"][:, None] + DAY * np.arange(1, 15)
    count = {}
    for j, name in enumerate(SITES):
        for k in (17.5, 20.5):
            valid = np.isfinite(y["daily"][:, :, j]) & x["ready"][:, j, None]
            warm = y["daily"][:, :, j] > k
            count[name + str(k)] = {
                "days": len(np.unique(days[valid])),
                "warm_days": len(np.unique(days[valid & warm])),
                "warm_predictions": int((valid & warm).sum()),
            }
    return count
