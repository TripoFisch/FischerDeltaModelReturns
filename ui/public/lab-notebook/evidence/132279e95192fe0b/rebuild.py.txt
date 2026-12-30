"""Reconstruct the local point forecast from source controls under data delay."""

import numpy as np
from fdmr_plugins.river_routing import heat
from inputs import HERE, SITES, STEP, digest, load
from shadow import Clock, pool, smooth

DAY = 96
WEEK = 7 * DAY
PROJECT = HERE.parent / "delta_heat_change_20261230/projection.json"
SUN = HERE.parent / "delta_heat_events_20261230/daylight.json"


def packet(key, archive, source):
    path = source / (key + ".npz")
    info = load(path.with_suffix(".json"))
    assert digest(path) == info["array_sha256"]
    with np.load(path) as f:
        values = {k: f[k] for k in ("past", "clock", "air", "base")}
    anchors = load(PROJECT)["issues"][key]["meta"]
    light = load(SUN)["issues"][key]["meta"]
    assert info["issue"] == anchors["issue"] == light["issue"]
    assert info["water"] == anchors["water"] == light["water"]
    # Use only meteorology/geometry terms from the earlier calculations.
    # No earlier weights, fitted slopes or measured initial states are reused.
    values["depth"] = {k: r["depth_m"] for k, r in anchors["estimates"].items()}
    values["solar"] = {k: r["changes"]["section"] for k, r in light["effects"].items()}
    values["receipt"] = {"depth": digest(PROJECT), "sunlight": digest(SUN)}
    t = values["clock"][WEEK:]
    for label, field, key2 in (
        ("heatrenewal", "warm", "warm"),
        ("heatinfluence", "future", "other"),
        ("tags", "initial", "initial"),
    ):
        src = archive / label / (key + ("-C" if label != "tags" else "") + ".npz")
        meta = load(src.with_suffix(".json"))
        assert meta["water"] == info["water"]
        values["receipt"][label] = digest(src)
        if label != "tags":
            assert (
                meta["issue"] == info["issue"]
                and meta["restart"] <= info["issue"] - 143 * 3600
            )
            assert meta["array"] == values["receipt"][label]
        with np.load(src) as f:
            assert list(f["sites"]) == list(SITES)
            np.testing.assert_array_equal(f["times"][: len(t)], t)
            values[key2] = f[field][: len(t)]
            if label == "heatrenewal":
                np.testing.assert_array_equal(values["base"], f["future"][: len(t)])
            elif label == "tags":
                values["sensitivity"] = (f["plus"][: len(t)] - f["minus"][: len(t)]) / 2
    return info, values


def thermal_weight(history, depth, weather, offset):
    earlier = weather[:WEEK]
    later = weather[WEEK : 2 * WEEK]
    net = heat.net_flux(history, *earlier.T)
    keep = np.isfinite(history)
    x = []
    means = []
    power = []
    for j in range(7):
        k = keep & (np.arange(WEEK) // DAY == j)
        if k.sum() >= 80:
            x.append(j)
            means.append(history[k].mean())
            power.append(net[k].mean())
    if len(x) < 5:
        return 0.5
    t = np.array(x) - np.mean(x)
    slope = t @ np.array(means) / (t @ t)
    residual = heat.RHO_CP * depth * slope / 86400.0 - np.mean(power)
    initial = np.nanmean(history[-100:])
    projected = heat.net_flux(initial, *later.T).reshape(7, DAY).mean(axis=1)
    total = projected + residual + offset
    rms = np.sqrt(np.mean(total**2))
    return float(np.clip(0.5 - 0.5 * total.mean() / rms, 0.0, 1.0)) if rms else 0.5


def blurred(y):
    radius = 288
    k = np.exp(-np.sqrt(2.0) * np.abs(np.arange(-radius, radius + 1)) / 96)

    def convolution(x):
        return np.convolve(x, k, mode="full")[radius : radius + len(y)]

    return convolution(y) / convolution(np.ones_like(y))


def estimate(z, site, j, data):
    temp = z[-100:]
    use = np.isfinite(temp)
    if use.sum() < 80 or not use[-5:].any():
        return data["base"][:, j], False
    if site not in data["depth"] or site not in data["solar"]:
        raise ValueError("No matching environmental forcing")
    coef = thermal_weight(z, data["depth"][site], data["air"], data["solar"][site])
    recent = temp[use]
    last = recent[-1]
    difference = (recent - data["warm"][:, j][use]).mean()
    air = data["base"][:, j]
    other = data["other"][:, j]
    pulse = np.clip(data["sensitivity"][:, j], 0.0, 1.0)
    old = np.clip(data["initial"][:, j], 0.0, 1.0)
    coupled = np.minimum(old, pulse)
    low = smooth(np.column_stack([air, other]), 100)
    a = low[:, 0] - low[0, 0]
    b = low[:, 1] - low[0, 1]
    scale = a * a + (a - b) ** 2
    strength = np.divide(a * a, scale, out=np.zeros_like(a), where=scale > 0)
    daily = recent.mean() + air - low[:, 0]
    trend = daily + a * strength
    ramp = np.minimum(np.arange(1, len(air) + 1) / 100, 1.0)
    moving = last * (1 - ramp) + ramp * (air + difference * pulse)
    mixed = last * (1 - ramp) + ramp * (
        coupled * daily + (old - coupled) * trend + (1 - old) * other
    )
    point = coef * moving + (1 - coef) * mixed
    slow = smooth(point[:, None], 100)[:, 0]
    return point + ramp * (blurred(slow) - slow), True


def launch(info, data, delay, *, retrospective=True):
    """Apply a single cutoff to every input, even the neighboring stations."""
    if delay not in (0, 1, 2, 4):
        raise ValueError("Unexpected delay")
    t = data["clock"]
    issue = info["issue"]
    assert t[WEEK - 1] == issue
    z = data["past"].copy()
    z[t[:WEEK] > issue - delay * STEP] = np.nan
    available = []
    clocks = []
    local = []
    held = []
    for j, s in enumerate(SITES):
        idx = np.flatnonzero(np.isfinite(z[:, j]))
        last = int(t[idx[-1]]) if len(idx) else issue - 7 * 86400
        assert last <= issue - delay * STEP
        held.append(z[idx[-1], j] if issue - last <= 25 * 3600 and len(idx) else np.nan)
        point, supported = estimate(z[:, j], s, j, data)
        enough = (np.isfinite(z[DAY:]) & np.isfinite(z[:-DAY])).sum(axis=0)
        available.append(supported and enough[j] >= 400)
        clocks.append(Clock(issue, info["cycle"], last, None))
        local.append(point)
    p = np.column_stack(local)
    borrowed, usable = pool(clocks, t[WEEK:], p, available, retrospective=retrospective)
    return {
        "plain": borrowed,
        "pair": p,
        "hold": np.broadcast_to(held, p.shape),
    }, usable
