"""Compare disappearing heat pulses and persistent heat without later forecasts."""

import numpy as np
from ri_methods import CHAINS, DAY, correction, known

from px_fit import cycle, local_signal, pulse


def available(a):
    return np.where(np.isfinite(a), np.clip(a, -1.5, 1.5), 0)


def simple(memory, x):
    return x[:, None] * (1 - np.exp(-DAY / memory))


def physical(index, history, fit, delay):
    pos = index - delay
    now = history[:, : 14 - delay]
    days = pos + np.arange(-now.shape[1] + 1, 1)
    assert days[-1] <= index and days[0] >= 0
    relative = now - (cycle(days) @ np.asarray(fit["cycle"])).T
    fast, sustained = pulse(relative)

    def factor(label):
        f = np.asarray(fit["models"][label]["bounded"])
        # Correction is relative to release time. Waiting a reporting day can
        # let part of a short pulse pass before the forecast itself begins.
        return f * np.exp(-delay / 3.0)

    def balance(label, x):
        return -available(x)[:, None] * factor(label)

    local = local_signal(fast)
    holdout = local_signal(fast, True)
    fixed = -simple(3, available(fast)) * np.exp(-delay / 3.0)
    falling = balance("pulse", fast)
    result = {
        "fast": fixed,
        "fast_half": 0.5 * fixed,
        "fitted": falling,
        "fitted_half": 0.5 * falling,
        "slow": balance("robust", sustained),
        "slow_half": 0.5 * balance("robust", sustained),
        "local": balance("local", local),
        "outside": balance("outside", holdout),
    }
    route = result["local"].copy()
    for k in CHAINS:
        # Replace local departures first. Then propagate a fraction of the
        # common incoming pulse from the upper end of the chain to each site.
        for j, target in enumerate(k):
            r = j / (len(k) - 1)
            change = falling[k[0]]
            delayed = np.r_[0.0, change[:-1]]
            common = ((1 - r) * change + r * delayed) * np.exp(-r)
            use = np.isfinite(local[target]) and np.isfinite(fast[k[0]])
            if use:
                route[target] += 0.5 * common
    result["route"] = route
    return result, fast


def lagged(original, index):
    current = original[-1]
    # Array order is launch, station, lead. The new target on day d was
    # forecast at lead d+lag by a run launched lag days earlier.
    members = [current]
    extrap = [np.zeros_like(current)]
    for lag in (1, 2, 3):
        if len(index) <= lag or index[-1] - index[-1 - lag] != lag:
            continue
        estimate = np.full_like(current, np.nan)
        estimate[:, :-lag] = original[-1 - lag, :, lag:]
        members.append(estimate)
        change = estimate - current
        last = change[:, -lag - 1 : -lag]
        change[:, -lag:] = last * np.exp(-np.arange(1, lag + 1) / 3)
        extrap.append(change)

    def mean(a):
        return np.nansum(a, axis=0) / np.maximum(np.isfinite(a).sum(0), 1)

    from ri_methods import pool

    return {
        "ensemble": available(mean(np.stack(members)) - current),
        "median_runs": available(pool(np.stack(members), axis=0) - current),
        "taper": available(mean(np.stack(extrap))),
    }


def estimate(index, history, original, met, fit, delay):
    j = index[-1]
    assert len(original) == len(index)
    result = {"base": np.zeros((9, 14))}
    fixed, departure = physical(j, history, fit, delay)
    result.update(fixed)
    err, pairs = known(index, history, original[:-1], delay)
    earlier = correction(err)
    for tag in ("local", "age", "shared", "fading"):
        z = earlier[tag]
        result["plus_" + tag] = 0.5 * z
        result["less_" + tag] = -0.5 * z
    # A forecast air trend with opposite sign is a necessary condition for
    # this weather-gated variant, but it cannot demonstrate surface cooling.
    air = met.mean(-1)
    opposite = (air[1:] - air[0]) * departure[:, None] < 0
    result["weather"] = np.where(opposite, -0.5 * earlier["local"], 0)
    result["weather_pulse"] = np.where(opposite, 0.5 * fixed["fitted"], 0)
    result.update(lagged(original, index))
    assert all(v.shape == (9, 14) and np.isfinite(v).all() for v in result.values())
    return result, len(pairs)


def unit(fit):
    blank = np.zeros((9, 14))
    index = np.arange(13, 17)
    forecasts = index[:, None, None] + DAY + np.zeros((1, 9, 1))
    for z in lagged(forecasts, index).values():
        assert np.all(z == 0)
    reversed_runs = np.ascontiguousarray(forecasts[::-1])
    f = lagged(reversed_runs, index)
    assert not f["ensemble"][:, -1].any() and not f["median_runs"][:, -1].any()
    assert np.all(f["taper"][:, -1] > 0)
    day = 16 + np.arange(-13, 1)
    stable = (cycle(day) @ np.asarray(fit["cycle"])).T
    values, _ = physical(16, stable, fit, 0)
    for v in values.values():
        np.testing.assert_allclose(v, blank, atol=1e-12)
    hot, _ = physical(16, stable + np.eye(1, 14, 13), fit, 0)
    cold, _ = physical(16, stable - np.eye(1, 14, 13), fit, 0)
    for k, v in hot.items():
        np.testing.assert_allclose(v, -cold[k], atol=1e-12)
    assert (hot["fast"] < 0).all()
