"""Signed transport velocity and changing wetted area from field support."""

import numpy as np
from fc_model import integral, native
from fc_trace import renton

from gd_source import (
    BED,
    CLOCK,
    FT,
    VELOCITY,
    X,
    area,
    save,
    series,
    stages,
    values,
)

# Approximate current meter and sampler locations from Figure 49. Applies
# to September, in August only a placement sensitivity.
METER = {
    "R": [509, 590],
    "F": [428, 536],
    "C": [469],
    "A": [1158, 1306],
    "M": [1214, 1430],
}
BOTTLE = {"R": 590, "F": 508, "C": 469, "A": 1200, "M": 1401}
BIN = 120


def spacing(day):
    return np.arange(CLOCK[day][0] - 4, CLOCK[day][1] + 1e-6, BIN / 3600)


def section_weight(s, delta, power=2 / 3, shift=0.0, fast=False):
    _, _, lw, poly = BED[s]
    x, y = np.array(poly).T
    xx = np.linspace(x[0], x[-1], 256, endpoint=False) + 0.5 * (x[-1] - x[0]) / 256
    height = np.interp(xx, x, y)
    d = np.maximum((height - lw) * 8.0 / 113 + delta[:, None], 0)
    um = (d ** (1 + power)).sum(axis=1) / d.sum(axis=1)
    pos = np.array(METER[s]) + shift * (x[-1] - x[0])
    bank = (np.interp(pos, x, y) - lw) * 8.0 / 113 + delta[:, None]
    ub = np.maximum(bank, 0) ** power
    if fast:
        u = ub.max(axis=1)
    else:
        u = ub.mean(axis=1)
    assert np.all(u > 0)
    return um / u


def interpolation(nodes, fields, x):
    x0 = np.array([X[s] for s in nodes])
    assert np.all(np.diff(x0) > 0)
    i = np.searchsorted(x0, x).clip(1, len(nodes) - 1)
    w = ((x - x0[i - 1]) / (x0[i] - x0[i - 1])).clip(0, 1)
    v = np.array([fields[s] for s in nodes])
    return np.ascontiguousarray((v[i - 1] * (1 - w)[:, None] + v[i] * w[:, None]).T)


def hydro(
    day,
    faces,
    flow="point",
    bias=0.0,
    scale=1.0,
    shape=2 / 3,
    shift=0.0,
    uniform=False,
    fast=False,
    omit=None,
    stretch=1.0,
    time_shift=0.0,
):
    grid = spacing(day)
    t = 0.5 * (grid[1:] + grid[:-1])
    delta = stages(day, grid - time_shift)
    a = {s: area(s, delta[s]) for s in BED}
    x = faces / stretch
    af = interpolation(list(BED), a, x)
    across = 0.5 * (af[1:] + af[:-1])
    if flow == "storage":
        assert not uniform and stretch == 1.0 and scale == 1.0 and bias == 0.0
        inflow = CLOCK[day][-1] * FT**3
        # Integrate A_t + Q_x = 0. Datum assumed common across periods,
        # no side inflows. Hold the Q and V scale beyond last survey.
        da = np.diff(af, axis=0) / BIN
        widths = np.diff(np.minimum(x, X["M"]))
        q = np.full_like(across, inflow)
        q[:, 1:] -= np.cumsum(0.5 * (da[:, :-1] + da[:, 1:]) * widths, axis=1)
        return grid, across, q / across
    meters = list(VELOCITY[day])
    velocity = {}
    for s in meters:
        tt = t - time_shift
        raw = values(day, s, "velocity", tt)
        if flow == "profile" and s in BED:
            d = 0.5 * (delta[s][1:] + delta[s][:-1])
            raw = raw * section_weight(s, d, shape, shift, fast)
        # A held endpoint is an input assumption. Use neighboring
        # Marginal velocity for Boeing before its short record.
        if s == "B":
            raw = np.where(tt < series(day, s, "velocity")[0][0], velocity["M"], raw)
        velocity[s] = raw
    if omit is not None:
        meters = [s for s in meters if s != omit]
    if flow == "steady":
        vel = np.full_like(across, 0.949 * FT)
    elif flow == "bulk":
        vel = np.broadcast_to(velocity["C"][:, None], across.shape).copy()
    elif flow in ("point", "profile", "ebb"):
        vel = interpolation(meters, velocity, x)
        if flow == "ebb":
            vel = np.maximum(vel, 0.0)
    else:
        raise ValueError(flow)
    return grid, (np.ones_like(across) if uniform else across), scale * vel + bias


def closures():
    section = renton()
    d = section.depth.mean()
    u = section.mean_u()
    laws, _ = native(u, section.w(), d, section.star)
    k = integral(section)
    f = section.depth[section.u < 0.8 * u].sum() / section.depth.sum()
    a = section.variance() / u**2
    slow = 1 - np.sqrt((1 - f) * a / f)
    fast = 1 + np.sqrt(f * a / (1 - f))
    assert slow > 0 and np.isclose(f * slow + (1 - f) * fast, 1)
    # Add independent bed dispersion in the pathways. The stationary
    # exchange term recovers the field-integral contribution at Renton.
    tau = k / section.variance()
    return {
        "u": u,
        "w": section.w(),
        "d": d,
        "star": section.star,
        "K": laws | {"field": k, "C120": 39.17324528119355 * FT**2},
        "slow": slow,
        "fast": fast,
        "fraction": f,
        "tau": tau,
        "variance": section.variance(),
    }


def field_profile():
    # Which sample estimates the mean? Treat the August 31 velocity
    # section as a proxy for low-flow point sampling at Renton.
    from fc_trace import RENTON

    surf = RENTON[:, 1]
    u = RENTON[:, 2:].mean(axis=1)
    x = RENTON[:, 0]
    panel = renton()
    true = panel.mean_u() / FT

    def at(p):
        return list(135.0 - (np.array(p) - 464) * 72.5 / 196.0)

    loc = at(METER["R"])
    bottle = at([BOTTLE["R"]])
    sampled = np.interp(loc, x, u).mean()
    result = {
        "u_field_fps": true,
        "meter_loc_ft": loc,
        "sampled_fps": sampled,
        "bottle_u_fps": np.interp(bottle, x, u)[0],
        "observed_ratio": true / sampled,
        "manning_ratio": section_weight("R", np.zeros(1))[0],
    }
    for p in (0.0, 0.5, 2.0 / 3.0):
        v = surf**p
        pred = v * true / np.average(v, weights=surf)
        result[str(p)] = {
            "weighted_rmse": np.sqrt(np.average((pred - u) ** 2, weights=surf)),
            "relative_speed": np.interp(loc, x, pred).mean() / true,
        }
    return result


def diagnostics():
    z = {"dispersion": closures(), "field_profile": field_profile()}
    faces = np.arange(0.0, 17000.0, 30.0)
    for day in ("aug", "sep"):
        grid, a, v = hydro(day, faces)
        t = 0.5 * (grid[1:] + grid[:-1])
        active = t >= CLOCK[day][0]
        _, _, vp = hydro(day, faces, "profile")
        _, _, vs = hydro(day, faces, "storage")
        delta = stages(day, t)
        result = {
            "storage_speed_peak": np.max(np.abs(vs)),
            "point_speed_peak": np.max(np.abs(v)),
            "placement_speed_peak": np.max(np.abs(vp)),
        }
        for s in BED:
            i = np.argmin(abs(faces - X[s]))
            lo, hi = series(day, s, "velocity")[0][[0, -1]]
            match = (t >= lo) & (t <= hi) & active
            row = {
                "depth_weight_min": section_weight(s, delta[s]).min(),
                "depth_weight_max": section_weight(s, delta[s]).max(),
                "n_h": match.sum() * BIN / 3600,
            }
            for key, w in [("point", v), ("mean", vp)]:
                balance = w[match, i] - vs[match, i]
                row[key] = {
                    "velocity_mean": w[match, i].mean(),
                    "storage_velocity_mae": np.abs(balance).mean(),
                    "sign_agreement": np.mean(w[match, i] * vs[match, i] > 0),
                    "storage_discharge_mae": np.mean(np.abs(balance) * a[match, i]),
                }
            result[s] = row
        z[day] = result
    save("velocities", z)


if __name__ == "__main__":
    diagnostics()
