"""Apply the fixed thermal, duration and spillover tests without updating sealed studies."""

import sys

import numpy as np

from feather_data import EARLY, SCENARIOS, launch
from feather_inputs import YEARS, read, save
from flow_feather import coefficients, predict
from skill_feather import (
    choose,
    controls,
    daily,
    distinct,
    event,
    exposures,
    grouped,
    objective,
    point,
    quarter,
    subset,
)

SPLIT = {
    "original": np.arange(39),
    "extension": np.arange(39, 43),
    "nonoverlap": np.array([0, 14, 22, 39, 40, 41, 42]),
}


def apply(y, variant, picks):
    x, z = launch(y, variant)
    daily, shape = predict(x, variant, picks)
    # Strip all later water values before reassembling every issue. The
    # checked row then has no access to even a later launch in the same file.
    clipped = []
    for n in range(1, 44):
        truncated, _ = launch(y, variant, n)
        checked = {k: v[-1:] for k, v in truncated.items()}
        clipped.append(checked)
        for k, v in checked.items():
            assert np.array_equal(v[0], x[k][n - 1], equal_nan=True)
    trial = {k: np.concatenate([u[k] for u in clipped]) for k in x}
    alt, profiles = predict(trial, variant, picks)
    for expected, rebuilt in ((daily, alt), (shape, profiles)):
        assert set(expected) == set(rebuilt)
        for name in expected:
            assert np.array_equal(expected[name], rebuilt[name], equal_nan=True)
    originals = controls(y, variant, x, z)
    # The earlier model's late-season curve was deliberately bounded to July.
    return x, z, daily, shape, originals


def masked(x, z, paths, profiles):
    digest = {}
    for label, series, target in (
        ("daily", paths, z["daily"]),
        ("hourly", profiles, z["observed"]),
    ):
        active = np.isfinite(target) & np.logical_and.reduce(
            [np.isfinite(p) for p in series.values()]
        )
        digest[label] = {
            k: grouped(v, np.where(active, target, np.nan)) for k, v in series.items()
        }
    return digest


def repeat(x):
    recent = x["hours"][:, -1, :4]
    mean = x["days"][:, -1, :4]
    # Where a cycle is incomplete retain the last measured daily mean as a
    # separate flat control. Never use it to repair verification measurements.
    cycle = np.where(
        np.isfinite(recent).all(-1, keepdims=True), recent, mean[..., None]
    )
    cycle = np.where(x["ready"][..., None], cycle, np.nan)
    return np.broadcast_to(cycle[:, None], (len(cycle), 14, 4, 24))


def pair_grl(q, y, predict_flow, observed_flow, cut, c):
    actual = observed_flow < cut
    forecast = predict_flow < cut
    ok = (
        np.isfinite(y)
        & np.isfinite(q)
        & np.isfinite(predict_flow)
        & np.isfinite(observed_flow)
    )
    return event((q > c) & forecast, (y > c) & actual, ok)


def focus(x, z, paths, profiles, prior, picks, ix):
    water = subset(z, ix)
    daily_q = paths[picks["daily"]][ix]
    hourly_q = profiles[picks["timing"]][ix]
    extra = {
        "last_day": (paths["mean"][ix], repeat(x)[ix]),
        "chosen": (daily_q, hourly_q),
    }
    if ix.max() < EARLY:
        extra["earlier"] = (prior["blend"][ix, :, 5:], prior["profile"][ix, :, 5:])
    ok = np.logical_and.reduce([np.isfinite(v[0]) for v in extra.values()])
    water["daily"] = np.where(ok, water["daily"], np.nan)
    water["observed"] = np.where(ok[..., None], water["observed"], np.nan)
    out = {"measured": distinct(subset(x, ix), water)}
    cut = coefficients("main")["grl_quartile"]
    qhold = np.broadcast_to(x["days"][ix, -1, 5, None], (len(ix), 14))
    for name, (q, h) in extra.items():
        summary = {
            "daily_error": grouped(q, water["daily"]),
            "hourly_error": grouped(h, water["observed"]),
        }
        for c in (17.5, 20.5):
            score = objective(q, h, water, c)
            score["riffle_quarters"] = quarter(water, h, c)
            score["gridley_low"] = pair_grl(
                q[:, :, 2],
                water["daily"][:, :, 2],
                qhold,
                water["flow"][:, :, 1],
                cut,
                c,
            )
            if ix.max() < EARLY:
                score["gridley_supplied_low"] = pair_grl(
                    q[:, :, 2],
                    water["daily"][:, :, 2],
                    prior["flow"][ix, :, 3],
                    water["flow"][:, :, 1],
                    cut,
                    c,
                )
            summary[str(c)] = score
        # Apply the 65 F screen from June onward only.
        start = ix[:, None] + np.arange(1, 15)
        month = (ix[:, None] >= 22) | (start >= 6)
        v = np.where(month, water["daily"][:, :, 3], np.nan)
        summary["riffle65"] = daily(q[:, :, 3], v, (65 - 32) * 5 / 9)
        out[name] = summary
    return out


def broad(z, paths, hours, prior, picks):
    # The five Sacramento series in this check are unchanged in every row.
    p = prior["blend"].copy()
    q = prior["profile"].copy()
    alt = p.copy()
    roll = q.copy()
    alt[:, :, 5:] = paths[picks["daily"]][:EARLY]
    roll[:, :, 5:] = hours[picks["timing"]][:EARLY]
    assert np.array_equal(roll[:, :, :5], q[:, :, :5], equal_nan=True)
    actual = np.where(np.isfinite(p) & np.isfinite(alt), prior["target"], np.nan)
    target = np.where(
        (np.isfinite(p) & np.isfinite(alt))[..., None], prior["hourly"], np.nan
    )
    return {
        "station_count": 9,
        "earlier": point(p, actual),
        "replacement": point(alt, actual),
        "hourly_earlier": point(q, target),
        "hourly_replacement": point(roll, target),
    }


def tests(t, p, z, prior, choice, delta):
    result = {}
    h = p[choice["timing"]]
    d = t[choice["daily"]]
    for group, ix in SPLIT.items():
        obs = z["daily"][ix] + delta
        water = z["observed"][ix] + delta
        check = {"chosen": (d[ix], h[ix]), "last_day": (t["mean"][ix], None)}
        if group == "original":
            check["earlier"] = (prior["blend"][:, :, 5:], prior["profile"][:, :, 5:])
        for key, (q, hour) in check.items():
            rec = {"error": grouped(q, obs)}
            for c in (17.5, 20.5):
                a = {
                    "daily": daily(q, obs, c),
                    "riffle": daily(q[:, :, 3], obs[:, :, 3], c),
                    "lower": daily(q[:, :, :3], obs[:, :, :3], c),
                }
                if hour is not None:
                    a["exposure"] = exposures(hour, water, c)
                rec[str(c)] = a
            result[group + "_" + key] = rec
    return result


def study(year, choice):
    x, z, t, h, old = apply(year, "main", choice)
    whole = masked(x, z, t, h)
    save("methods-" + str(year), whole)
    records = {k: focus(x, z, t, h, old, choice, ix) for k, ix in SPLIT.items()}
    records["all_rivers"] = broad(z, t, h, old, choice)
    save("episodes-" + str(year), records)
    perturb = {
        "main": tests(t, h, z, old, choice, 0.0),
        "verify_warm": tests(t, h, z, old, choice, 0.3),
        "verify_cold": tests(t, h, z, old, choice, -0.3),
    }
    for label in SCENARIOS[1:]:
        _inputs, obs, q, p, prior = apply(year, label, choice)
        perturb[label] = tests(q, p, obs, prior, choice, 0.0)
    save("shifts-" + str(year), perturb)
    print(year)
    for group in ("original", "extension"):
        for name, v in records[group].items():
            if name == "measured":
                continue
            rmse = v["daily_error"]["all"]
            print(
                group,
                name,
                [round(u["rmse"], 3) if u else None for u in rmse.values()],
                v["17.5"]["FRA"]["daily"],
                v["20.5"]["all"]["daily"],
            )


def years(phase):
    if phase == "development":
        return (2023,)
    if phase == "challenge":
        from seal_feather import check

        check()
        return YEARS[3:]
    raise ValueError("Specify development or challenge")


if __name__ == "__main__":
    phase = sys.argv[1]
    if phase == "development":
        x, z = launch(2023)
        save("selection", choose(x, z))
    for year in years(phase):
        study(year, read("selection")["picked"])
