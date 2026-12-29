"""Pre-issue upstream wave and persistence models for one lower sensor."""

import fdmr_py as f
import numpy as np

from pw_route import DEPTH
from pw_source import H, read

CONTROLS = ("hold", "mean", "repeat")


def saturation(t):
    k = 273.15 + t
    return np.exp(
        -139.34411
        + 1.575701e5 / k
        - 6.642308e7 / k**2
        + 1.243800e10 / k**3
        - 8.621949e11 / k**4
    )


def cycle(x, n):
    return x[..., np.arange(n) % 24 - 24]


def tile(x, n):
    return np.repeat(x[..., None], n, axis=-1)


def controls(z, n):
    return {
        "hold": tile(z[:, 0, -1], n),
        "repeat": cycle(z[:, 0], n),
        "mean": tile(z[:, 0, -24:].mean(axis=-1), n),
    }


def adaptive(temp, oxy, nominal=7):
    # Compare departures 24 hours apart. Profiles may have different
    # levels. Use a fixed timing prior and no future observations.
    costs = []
    for lag in range(3, 14):
        penalty = ((lag - nominal) / 4.0) ** 2
        for x, scale in ((temp, 0.3), (oxy, 0.2)):
            departures = x[:, :, 24:] - x[:, :, :24]
            residual = departures[:, 0, -10:] - departures[:, 1, -10 - lag : -lag]
            penalty = penalty + np.mean(np.log1p((residual / scale) ** 2), axis=1)
        costs.append(penalty)
    score = np.stack(costs, 1)
    p = np.exp(-2.0 * (score - score.min(axis=1, keepdims=True)))
    p /= p.sum(axis=1, keepdims=True)
    return np.pad(p, ((0, 0), (3, 34)))


def filtered(y, w, n):
    # Arrival-weighted history. No future upstream observation is
    # available. Repeat the latest daily cycle to extend past the issue.
    ext = np.concatenate((y, cycle(y, n)), axis=-1)
    views = np.lib.stride_tricks.sliding_window_view(ext, 48, axis=-1)
    if w.ndim == 1:
        return np.einsum("ntj,j->nt", views, w[::-1])
    return np.einsum("ntj,nj->nt", views, w[:, ::-1])


def pulse(x, w, n):
    local, up = x[:, 0], x[:, 1]
    tt = np.arange(1, n + 1)
    source = filtered(up, w, n)
    shifted = source[:, 1:] - source[:, :1]
    direct = local[:, -1:] + shifted
    base = local[:, -24:].mean(axis=1, keepdims=True)
    translated = source - up[:, -24:].mean(axis=1, keepdims=True) * w.sum(
        axis=-1, keepdims=True
    )
    equilibrium = base + translated[:, 1:]
    atten = np.exp(-tt / 24.0)
    anchored = equilibrium + (local[:, -1:] - base - translated[:, :1]) * atten
    # Isolate the increment carried from the most recently measured
    # day relative to just repeating yesterday's downstream cycle.
    departure = up[:, -24:] - up[:, :24]
    innovations = np.concatenate((np.zeros_like(departure), departure), axis=1)
    finite = np.concatenate((innovations, np.zeros((len(x), n))), axis=1)
    delta = np.lib.stride_tricks.sliding_window_view(finite, 48, axis=-1)[:, 1:]
    gain = (
        np.einsum("ntj,j->nt", delta, w[::-1])
        if w.ndim == 1
        else np.einsum("ntj,nj->nt", delta, w[:, ::-1])
    )
    repeat = cycle(local, n)
    return {
        "direct": direct,
        "cycle": equilibrium,
        "anchor": anchored,
        "settle": base + (anchored - base) * np.exp(-tt / 48.0),
        "pulse": repeat + gain,
        "expired": repeat + (anchored - repeat) * np.exp(-tt / 12.0),
    }


def bio(thermal, d0, u, h):
    # Use the native recurrence with a one-hour step at the two
    # equilibria. Dissolved concentration follows a linear map above
    # zero. Verify against direct evaluations in the synthetic checks.
    slope = f.bio_step_dissolved_oxygen(
        1.0, 15.0, u, h, 0.0, H
    ) - f.bio_step_dissolved_oxygen(0.0, 15.0, u, h, 0.0, H)
    gain = np.exp(np.log(slope) * 1.024 ** (thermal - 15))
    S = saturation(thermal)
    out = np.empty_like(thermal)
    last = d0.copy()
    for j in range(thermal.shape[1]):
        last = gain[:, j] * last + (1.0 - gain[:, j]) * S[:, j]
        out[:, j] = last
    return out


def forecasts(x, age):
    n = 336 + age
    t = x[:, :, 0]
    o = x[:, :, 1]
    bank = read("arrival")["cases"]
    t_out = controls(t, n)
    o_out = controls(o, n)
    deficit = o - saturation(t)
    weights = {name: np.array(z["weights"]) for name, z in bank.items()}
    weights["adaptive"] = adaptive(t, o)
    for key, w in weights.items():
        thermal = pulse(t, w, n)
        oxygen = pulse(o, w, n)
        for label, q in thermal.items():
            if label != "anchor" and key not in ("plug", "river", "shear", "adaptive"):
                continue
            name = key + "_" + label
            t_out[name] = q
            o_out[name] = oxygen[label]
        if key not in ("plug", "river", "shear", "adaptive"):
            continue
        change = pulse(deficit, w, n)
        for label in ("pulse", "anchor", "settle"):
            o_out["residual_" + key + "_" + label] = (
                saturation(thermal[label]) + change[label]
            )
    for depth in (3.0, DEPTH):
        z = t_out["shear_anchor"]
        speed = bank["shear"]["u"]
        o_out["react_" + str(int(depth))] = bio(z, o[:, 0, -1], speed, depth)
    # Common atmospheric cycle without a travel time, retaining local mean.
    for local, table in ((t, t_out), (o, o_out)):
        daily = cycle(local, n)
        center = local[:, :, -24:].mean(axis=-1, keepdims=True)
        table["shared"] = center[:, 0] + (daily - center).mean(axis=1)
    for table in (t_out, o_out):
        for name, v in table.items():
            assert v.shape == (len(x), n) and np.all(np.isfinite(v))
            table[name] = v[:, age:]
    return {"T": t_out, "O": o_out}
