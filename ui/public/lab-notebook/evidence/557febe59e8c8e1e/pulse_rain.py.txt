"""Respond to the six-hour accumulation timeline and retain the tail volume."""

import csv
from datetime import date, timedelta

import numpy as np

from gauges_rain import CRE, loc, read
from rainfall import depth_scale, physics
from training import NATURAL


def snow_fraction():
    table = np.zeros((13, 3, 2))
    ledger = read("daymet-training")
    terrain = read("terrain")
    for j, name in enumerate(NATURAL):
        wet = np.zeros((13, 3))
        liquid = np.zeros_like(wet)
        for z in range(3):
            lines = loc(ledger[name + str(z) + ".csv"]).read_text().splitlines()
            for row in csv.reader(lines[7:]):
                day = date(int(row[0]), 1, 1) + timedelta(days=int(row[1]) - 1)
                precip = float(row[2])
                wet[day.month, z] += precip
                if float(row[3]) + float(row[4]) > 0:
                    liquid[day.month, z] += precip
        for mode, weights in enumerate(
            [np.ones(3), np.array(terrain[name]["daymet_weights"])]
        ):
            table[1:, j, mode] = (liquid[1:] @ weights) / (wet[1:] @ weights)
    assert np.all(np.isfinite(table)) and np.all((table >= 0) & (table <= 1))
    return table


def triangle(mean_hours):
    """Integrate a symmetric hydrograph over each hourly release bin."""
    x = np.arange(int(np.ceil(2 * mean_hours)) + 1) / mean_hours
    cdf = np.where(x < 1, x * x / 2, 1 - np.maximum(2 - x, 0) ** 2 / 2)
    weights = np.diff(cdf)
    assert abs(weights.sum() - 1) < 1e-9 and weights.min() >= 0
    return weights


def lag_response(input_h, rain_params, geo, key, history, last, reference, scale):
    mode, rule = key.split("-")
    a, b, c = rain_params[mode]
    gain = (b + c) / (1 - a)
    base = rain_params["base"] / scale
    start = last * scale
    depth = 0
    cap = rain_params["cap"]
    if mode == "tank":
        depth = cap * np.mean(reference <= np.mean(history[-14:]))
    released = np.zeros(4000)
    total = 0
    times = []
    site = geo["velocity"]
    for index, p in enumerate(input_h):
        if mode == "tank":
            depth *= np.exp(-1 / (24 * rain_params["tau"]))
            retained = (cap - depth) * (-np.expm1(-p / cap))
            depth += retained
            p = max(0, p - retained)
        runoff = p * gain
        mean = geo["mean_hours"]
        if rule == "12h":
            mean = 12
        if rule == "vary":
            instantaneous = base + runoff * 24 / scale
            q = np.clip(instantaneous, site["min_flow"], site["max_flow"])
            v = site["qspeed"] * q ** site["exponent"]
            mean *= site["at_flood_m_s"] / v
        times.append(mean)
        w = triangle(mean)
        released[index : index + len(w)] += runoff * w
        total += runoff
    assert abs(total - released.sum()) < 1e-7 and total <= input_h.sum() + 1e-7
    residual = base + (start / scale - base) * a ** ((np.arange(356) + 0.5) / 24)
    q = residual + released[:356] * 24 / scale
    return q[20:].reshape(14, 24).mean(1), {
        "runoff_mm": total,
        "before_mm": released[:20].sum(),
        "window_mm": released[20:356].sum(),
        "tail_mm": released[356:].sum(),
        "min_h": min(times),
        "max_h": max(times),
    }


def alternatives(gefs, gefs_hourly, day, params, grid, hist, last):
    out = {}
    audit = {}
    geo = read("terrain")
    factor = depth_scale()
    for mode in ["linear", "tank"]:
        for rule in ["12h", "mapped", "vary"]:
            key = mode + "-" + rule
            waves = []
            audit[key] = {}
            for j, i in enumerate(CRE):
                station = NATURAL[j]
                q, details = lag_response(
                    gefs_hourly[:, j],
                    params[j],
                    geo[station],
                    key,
                    hist[:, i],
                    last[i],
                    grid[:, i],
                    factor[j],
                )
                waves.append(q)
                audit[key][station] = details
            out[key] = np.column_stack(waves)
    fractions = snow_fraction()
    for weight, variant in enumerate(["equal", "elevation"]):
        # Stored snow is set aside, no assumed melt during the horizon.
        d = date.fromisoformat(day)
        f = fractions[[(d + timedelta(days=i)).month for i in range(15)], :, weight]
        liquid = gefs * f[:, None, :]
        audit[variant] = {"snow_mm": np.sum(gefs[:, 0] - liquid[:, 0], axis=0).tolist()}
        models = physics(liquid, grid, hist, last, params)
        for mode in ["linear", "tank"]:
            out[mode + "-" + variant] = models[mode]
    return out, audit


def consensus(points):
    names = ["rain-" + k for k in ("linear", "dynamic", "tank", "shape-volume")]
    joint = np.stack([points[k][:, :3] for k in names])
    return {
        "committee-mean": joint.mean(0),
        "committee-median": np.median(joint, axis=0),
    }


def hybrid(points, last, grid):
    if "NOAA-mean" not in points:
        return {}
    idx = CRE + [5]
    q = points["NOAA-mean"]
    r = points["rain-committee-mean"]
    threshold = np.quantile(grid[:, idx], 0.95, axis=0)
    # Favor native inputs for pre-existing high flows, where a fresh runoff
    # simulation misses the unmeasured water still in transit at launch.
    weight = 1 / (2 + last[idx] / threshold)
    points = {
        "hybrid-half": (q + r) / 2,
        "hybrid-geometric": np.sqrt(q * r),
        "hybrid-state": weight * r + (1 - weight) * q,
    }
    return points


def envelopes(points, bands):
    if "native" not in bands:
        return {}
    lo, hi = bands["native"]
    joint = np.stack(
        [points["rain-" + k] for k in ("linear", "dynamic", "tank", "shape-volume")]
    )
    d = np.abs(points["rain-committee-mean"] - points["NOAA-mean"])
    return {
        "bracket": (np.minimum(lo, joint.min(0)), np.maximum(hi, joint.max(0))),
        "disagreement": (np.maximum(0, lo - d), hi + d),
    }
