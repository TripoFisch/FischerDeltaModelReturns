"""Forecast trajectories from the two prior days, the fixed route and issued air."""

import fdmr_py
import numpy as np

from ox_map import read

COLUMNS = {"slow": (0.03, 15.0), "middle": (0.10, 8.0), "fast": (0.25, 3.0)}
BASE = ("hold", "mean")


def saturated(t):
    # Sturgeon and USGS Office of Water Quality Technical Memorandum 2011.03.
    k = t + 273.15
    return np.exp(
        -139.34411
        + 1.575701e5 / k
        - 6.642308e7 / k**2
        + 1.243800e10 / k**3
        - 8.621949e11 / k**4
    )


def repeats(a, n):
    return np.broadcast_to(a[..., -1:], (*a.shape[:-1], n))


def cycle(a, n):
    return a[..., np.arange(n) % 24 - 24]


def heat(f):
    recent = f["history"][:, :, 0]
    age = f["age"]
    n = 336 + age
    base = recent[:, :, -24:].mean(-1, keepdims=True)
    result = {
        "hold": repeats(recent, n),
        "mean": repeats(base, n),
        "repeat": cycle(recent, n),
    }
    air = f["air"]
    target = (air[:, 1:] - air[:, :1])[:, None]
    # Filter regional changes without assuming regional air equals pool water.
    for name, tau in (("weather", 4.0), ("slow", 10.0)):
        shift = np.zeros(target.shape[:2])
        traj = []
        for j in range(14):
            shift += (1.0 - np.exp(-1.0 / tau)) * (target[..., j] - shift)
            traj.append(shift.copy())
        a = np.repeat(np.stack(traj, -1), 24, axis=-1)
        result[name] = result["repeat"] + 0.2 * np.pad(a, ((0, 0), (0, 0), (age, 0)))
    # Average the two water paths' most recent cycles, retaining local means.
    pair = cycle(recent, n)
    common = (pair - base).mean(axis=1, keepdims=True)
    weight = np.exp(-np.arange(1, n + 1) / 48.0)
    result["paired"] = base + common + (pair - base - common) * weight
    return result


def column(start, thermal, velocity, depth, sink, scale=1.0):
    # Scaling concentration and sink gives the same linear recurrence
    # with saturation multiplied by scale until the nonnegative limit.
    out = np.empty_like(thermal)
    for idx in np.ndindex(start.shape):
        oxygen = float(start[idx] / scale)
        for h, temp in enumerate(thermal[idx]):
            oxygen = fdmr_py.bio_step_dissolved_oxygen(
                oxygen, float(temp), velocity, depth, sink / scale, 3600.0
            )
            out[idx][h] = oxygen * scale
    return out


def controls(f):
    t = heat(f)
    d = f["history"][:, :, 1]
    n = t["mean"].shape[-1]
    return {
        "hold": repeats(d, n),
        "mean": repeats(d[:, :, -24:].mean(-1, keepdims=True), n),
        "repeat": cycle(d, n),
    }


def transfer(past, future, h):
    # Change since the last reading, with the shift applied identically
    # to the initialization and the upstream trajectory.
    series = np.concatenate((past[:, 1], future[:, 1]), axis=-1)
    assert 0 < h < 48
    center = series[:, 47 - h : 48 - h]
    delayed = series[:, 48 - h : 48 - h + future.shape[-1]]
    z = future.copy()
    z[:, 0] = past[:, 0, -1:] + delayed - center
    return z


def chemical(f, trajectory):
    t, d = f["history"][:, :, 0], f["history"][:, :, 1]
    n = trajectory.shape[-1]
    scale = f["pressure"]
    s = scale * saturated(trajectory)
    gap = d - scale * saturated(t)
    last = gap[:, :, -24:].mean(-1, keepdims=True)
    other = gap[:, :, :24].mean(-1, keepdims=True)
    shared = last.mean(axis=1, keepdims=True)
    gain = (last - other).mean(axis=1, keepdims=True)
    phase = cycle(gap, n)
    a = np.arange(1, n + 1)
    dec = np.exp(-a / 72.0)
    cycle_diff = phase - last
    estimates = {
        "capacity": s,
        "level": s + gap[:, :, -1:],
        "phase": s + phase,
        "exchange": s + phase * dec,
        "common": s + shared + (last - shared) * dec + cycle_diff,
        "momentum": s
        + shared
        + (last - shared) * dec
        + cycle_diff.mean(1, keepdims=True)
        + gain * (1 - np.exp(-a / 24.0)),
    }
    for key, (speed, depth) in COLUMNS.items():
        for variant, sink in (("none", 0.0), ("demand", 0.1)):
            estimates[key + "_" + variant] = column(
                d[:, :, -1], trajectory, speed, depth, sink, scale
            )
    for direction, hours in read("path")["lag_hours"].items():
        z = [transfer(gap, phase, round(hours * k)) for k in (0.8, 1.0, 1.2)]
        estimates["arrival_" + direction] = s + z[1]
        estimates["spread_" + direction] = s + 0.25 * (z[0] + 2 * z[1] + z[2])
    for k, z in estimates.items():
        assert np.all(np.isfinite(z))
        estimates[k] = np.maximum(0.0, z)
    return estimates


def output(f, water):
    t = heat(f)
    oxygen = controls(f) | chemical(f, t[water])
    idx = f["age"]
    temp = {k: v[..., idx:] for k, v in t.items()}
    return temp, {k: v[..., idx:] for k, v in oxygen.items()}


def water_of(k, water):
    return k if k in ("hold", "mean", "repeat") else water
