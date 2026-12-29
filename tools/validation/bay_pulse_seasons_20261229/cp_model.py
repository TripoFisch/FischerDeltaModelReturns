"""Reconstruct only the seasonal baseline and physically bounded pulse alternatives."""

from functools import lru_cache

import numpy as np
from dynamic_source import forecast
from forcing_source import DAY, RANGE, launch, shift, stamp
from px_fit import pulse

from cp_fit import departures, ref
from cp_source import read

GROUPS = {"Sacramento": slice(0, 5), "Feather": slice(5, 8)}
CASES = {
    "main": ("main", 0, 1),
    "warm": ("main", 1, 1),
    "cold": ("main", -1, 1),
    "embargo": ("embargo", 0, 1),
    "civil": ("civil", 0, 1),
    "same": ("main", 0, 0),
    "delayed": ("main", 0, 2),
}


@lru_cache
def responses(clock):
    p = read("response")
    mode = "civil" if clock == "civil" else "main"
    assert np.asarray(p[mode]["both"]["support"]).all()
    return np.asarray(p["earlier"]), np.asarray(p[mode]["both"]["bounded"])


def offsets(x, clock, delay):
    assert delay in (0, 1, 2)
    dates = x["time"][:, None] + DAY * np.arange(-13, 1 - delay)
    assert np.all(dates <= x["time"][:, None] - delay * DAY)
    a = x["history"][:, :8, : 14 - delay]
    h = departures(dates, a, ref(clock))
    departure, _ = pulse(h)
    p = np.where(np.isfinite(departure), np.clip(departure, -1.5, 1.5), 0.0)
    strength = 0.5 * np.exp(-delay / 3)
    spring, autumn = responses(clock)
    air = x["met"].mean(-1)
    delta = air[:, 1:] - air[:, :1]
    match = delta[:, None, :] * p[:, :, None] < 0
    pulse_s = -strength * p[:, :, None] * spring
    pulse_a = -strength * p[:, :, None] * autumn
    primary = np.where(match, pulse_s, 0.0)
    front = np.zeros_like(delta)
    front[:, 1:] = (
        np.lib.stride_tricks.sliding_window_view(air, 3, axis=1).mean(-1) - air[:, :1]
    )
    supported = (np.abs(front[:, None]) >= 1) & (front[:, None] * p[:, :, None] < 0)
    head = p[:, [0, 0, 0, 0, 0, 5, 5, 5]]
    local = np.where(p * head > 0, p - head, 0.0).clip(-1.5, 1.5)
    source = np.where(match, -strength * local[:, :, None] * autumn, 0.0)
    return {
        "pulse": primary,
        "autumn": np.where(match, pulse_a, 0.0),
        "front": np.where(supported, pulse_a, 0.0),
        "source": source,
        "fixed": pulse_s,
        "opposite": -primary,
    }


def mask(x, clock, delay, o):
    masked = {k: v.copy() for k, v in x.items()}
    if delay:
        masked["history"][:, :, -delay:] = np.nan
    test = offsets(masked, clock, delay)
    for k, v in o.items():
        np.testing.assert_array_equal(v, test[k])
        assert np.isfinite(v).all()


def subset(x, select):
    return {k: v[select] for k, v in x.items()}


def reconstruct(x, clock):
    m = forecast(x, ref(clock), clock)
    return {
        k: m[name][:, :8]
        for k, name in (("base", "fortnight"), ("last", "hold"), ("mean", "mean"))
    }


def replay(year, case):
    clock, delta, delay = CASES[case]
    raw, truth, count = launch(year, "summer", clock)
    now = raw["time"]
    ix = (now >= stamp(f"{year}-08-01")) & (now <= stamp(f"{year}-11-19"))
    assert ix.sum() == 111
    x = shift(subset(raw, ix), delta)
    dates = x["time"][:, None] + RANGE * DAY
    assert np.all(dates > x["time"][:, None]) and np.all(np.diff(x["time"]) == DAY)
    assert dates[-1, -1] == stamp(f"{year}-12-03")
    # launch() checks the weather forecast initialization, field and index
    # publication stamps, separately from observation timestamps.
    assert x["met"].shape == (111, 15, 3) and np.isfinite(x["met"]).all()
    first = reconstruct(x, clock)
    o = offsets(x, clock, delay)
    mask(x, clock, delay, o)
    for j in (0, 55, 110):
        only = subset(x, slice(j, j + 1))
        fresh = reconstruct(only, clock)
        single = offsets(only, clock, delay)
        for name, refset, full in (("daily", fresh, first), ("changes", single, o)):
            for k, v in refset.items():
                np.testing.assert_allclose(
                    v[0], full[k][j], atol=1e-10, rtol=0, err_msg=name + k
                )
    pred = first | {k: first["base"] + v for k, v in o.items()}
    expected = np.isfinite(first["base"])
    for v in pred.values():
        np.testing.assert_array_equal(np.isfinite(v), expected)
    return x["time"], dates, truth[ix, :8], count[ix, :8], pred
