"""Thermal response to a slowly varying exchange temperature."""

import numpy as np
from forcing_source import training

from predict_spawn import coefficients, downstream
from prepare_spawn import LEAD, TIDX, average, records
from spawn_inputs import read, save

TAUS = (1, 3, 7)
MEMORY = tuple("memory_" + str(days) for days in TAUS)
HYSTERESIS = ("root_response", "range_response", "weather_range")
OUTLET = ("carry_heat", "half_heat", "reinforced")


def exposure(air, tau):
    # Apply the same causal, one-sided filter to each year's training series
    # or each weather trajectory. Missing weather resets accumulated memory.
    z = np.empty_like(air)
    z[:, 0] = air[:, 0]
    f = np.exp(-1 / tau)
    for d in range(1, z.shape[-1]):
        z[:, d] = np.where(
            np.isfinite(z[:, d - 1]), f * z[:, d - 1] + (1 - f) * air[:, d], air[:, d]
        )
    return z


def ranges(h):
    complete = np.isfinite(h).all(-1)
    span = np.ptp(h, axis=-1)
    return np.where(complete, span, np.nan)


def calibration(variant):
    _, _, raw = training(variant)
    air = raw[:, :80]
    v = np.stack([records(y, variant)[1][:, TIDX] for y in (2021, 2022)])
    daily = average(v)
    water = np.nanmean(ranges(v), axis=(0, 1))
    result = {
        "mean_water_range": water.tolist(),
        "mean_air_proxy_range": np.nanmean(np.ptp(air, axis=-1)),
    }
    for tau in TAUS:
        a = exposure(air.mean(-1), tau)
        x = (a[:, tau:] - a[:, :-tau])[..., None]
        y = daily[:, tau:] - daily[:, :-tau]
        ok = np.isfinite(x) & np.isfinite(y)
        n = ok.sum(axis=(0, 1))
        assert n.min() > 40
        xx = np.where(ok, x * x, 0).sum(axis=(0, 1))
        xy = np.where(ok, x * y, 0).sum(axis=(0, 1))
        gain = np.clip(xy / xx, 0, 1)
        result["memory_" + str(tau)] = {
            "n": n.tolist(),
            "slope": gain.tolist(),
            "tau": tau,
        }
    return result


def delayed(x, cal):
    air = x["met"].mean(-1)
    for name in MEMORY:
        fit = cal[name]
        b = exposure(air, fit["tau"])
        yield (
            name,
            np.array(fit["slope"])[None, :, None] * (b[:, None, 1:] - b[:, None, :1]),
        )


def sensitivity(x, cal, delta):
    swing = ranges(x["hourly"][:, :, -7:])
    valid = np.isfinite(swing).sum(-1) >= 3
    ratio = (
        np.nansum(swing, axis=-1)
        / np.maximum(np.isfinite(swing).sum(-1), 1)
        / np.array(cal["mean_water_range"])
    )
    factor = np.ptp(x["met"][:, 0], axis=-1) / cal["mean_air_proxy_range"]
    normal = ratio / np.maximum(0.25, factor[:, None])
    for name, scale in zip(HYSTERESIS, (np.sqrt(ratio), ratio, normal), strict=True):
        multiplier = np.where(valid, np.clip(scale, 0.5, 2.0), 1.0)
        yield name, delta * multiplier[:, :, None]


def estimates(x, t, clock, choice=None):
    cal = read("memory-fits")["civil" if clock == "civil" else "main"]
    fit = coefficients(clock)[0]
    start = t["mean"]
    increments = dict(delayed(x, cal))
    for name, v in increments.items():
        t[name] = start + v
    if choice is not None:
        change = increments[choice]
        for name, v in sensitivity(x, cal, change):
            t[name] = start + v
        # Treat the memory slope as path exchange. A persistent dam outlet
        # removes its own unconstrained atmospheric response. Propagate that
        # subtraction through the channel, permitting incomplete transfer.
        for name, factor in zip(OUTLET[:2], (1.0, 0.5), strict=True):
            p = t[choice].copy()
            for j in (0, 5):
                p = downstream(x, fit, p, j, -factor * change[:, j])
            t[name] = p
        # Continue a water trend only where future atmospheric heating or
        # cooling agrees. Decay the trend over the same exposure timescale.
        h = average(x["hourly"][:, :, -7:])
        trend = (h[:, :, -1] - h[:, :, 0]) / 6
        rise = trend[..., None] * np.cumsum(np.exp(-LEAD / cal[choice]["tau"]))
        p = t[choice].copy()
        reinforcement = np.where(change * rise > 0, rise, 0.0)
        p += reinforcement
        t["reinforced"] = p
    for k, v in t.items():
        assert np.array_equal(np.isfinite(start), np.isfinite(v)), k
        t[k] = np.clip(v, 0.5, 35)
    return t


if __name__ == "__main__":
    save("memory-fits", {name: calibration(name) for name in ("main", "civil")})
