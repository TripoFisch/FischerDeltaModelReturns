"""The forecaster receives only the previously archived predictions.

Two origins define reach increments. Keswick provides the Sacramento
upstream value for Bend, FTA the lower Feather upstream value for Gridley.
The change in heating is a scenario, not an inferred upstream temperature.
"""

from __future__ import annotations

import numpy as np

from hp_sources import DISJOINT, PAIRS, SITES

POINT = (
    "hold",
    "daily",
    "branch",
    "sqrt",
    "inverse",
    "exchange",
    "range",
    "range3",
    "both",
)
NEW = ("sqrt", "inverse", "exchange", "both")
SETS = ("intact", "shuffle", "center", "reflect", "recent", "timing", "symmetric_time")
FLOW = {j: k for j, k, _ in PAIRS}


def ratio(initial, flow):
    valid = np.isfinite(initial) & (initial > 0) & np.isfinite(flow) & (flow > 0)
    r = np.divide(
        initial,
        flow,
        out=np.ones(np.broadcast_shapes(initial.shape, flow.shape)),
        where=valid,
    )
    return np.clip(r, 0.5, 2.0)


def physics(base, up, r, rule):
    if rule == "inverse":
        change = r
    elif rule == "sqrt":
        change = np.sqrt(r)
    elif rule == "exchange":
        change = -np.expm1(-r) / (-np.expm1(-1.0))
    else:
        raise ValueError(rule)
    departure = base - up
    return base + np.where(np.isfinite(departure), departure * (change - 1), 0.0)


def point(f):
    base = f["t_branch_blend"]
    h = f["hour_cycle_branch_blend"]
    daily = {"hold": f["t_hold"], "daily": f["t_mean"], "branch": base}
    modes = {k: base.copy() for k in ("sqrt", "inverse", "exchange")}
    profile = {k: h.copy() for k in ("range", "range3", "both")}
    for j, k, up in PAIRS:
        r = ratio(f["flow_mean"][:, k], f["flow_prior"][:, k])
        for rule, x in modes.items():
            x[:, j] = physics(base[:, j], base[:, up], r, rule)
        pad = np.pad(r, ((0, 0), (2, 0)), constant_values=1.0)
        smooth = np.lib.stride_tricks.sliding_window_view(pad, 3, axis=1).mean(axis=-1)
        change = h[:, j] - base[:, j, :, None]
        profile["range"][:, j] = base[:, j, :, None] + np.sqrt(r)[:, :, None] * change
        profile["range3"][:, j] = (
            base[:, j, :, None] + np.sqrt(smooth)[:, :, None] * change
        )
        profile["both"][:, j] = (
            modes["exchange"][:, j, :, None] + np.sqrt(smooth)[:, :, None] * change
        )
    daily.update(modes)
    daily.update({"range": base, "range3": base, "both": modes["exchange"]})
    hourly = {k: v[..., None] + (h - base[..., None]) for k, v in daily.items()}
    for k in ("hold", "daily"):
        hourly[k] = np.repeat(daily[k][..., None], 24, axis=-1)
    hourly.update(profile)
    hourly["branch"] = h
    for k, q in hourly.items():
        assert np.allclose(q.mean(axis=-1), daily[k], equal_nan=True)
    return daily, hourly


def agency(f, paths):
    idx = list(DISJOINT)
    temp = f["t_branch_blend"][idx]
    q0 = f["flow_mean"][idx, 3]
    qloc = f["flow_prior"][idx, 3]
    qavg = paths.mean(axis=2)
    z = temp[:, 7]
    up = temp[:, 5]
    hold = f["flow_hold"][idx, 3]
    values = {
        "held": (f["t_hold"][idx, 7], hold),
        "local": (z, qloc),
        "official_q": (z, qavg),
    }
    for tag, x in (("local", qloc), ("official", qavg)):
        for method in ("sqrt", "exchange", "inverse"):
            values[tag + "_" + method] = (physics(z, up, ratio(q0, x), method), x)
    for method in ("sqrt", "exchange", "inverse"):
        r = ratio(q0[..., None], paths)
        values["traces_" + method] = (
            physics(z[..., None], up[..., None], r, method).mean(-1),
            qavg,
        )
    return values


def residuals(f, obs):
    # Require complete paired trajectories. Inference reuses no target.
    t = obs["temp"] - f["t_branch_blend"]
    flow = f["flow_prior"]
    a = obs["flow"]
    ok = (flow > 0) & (a > 0)
    q = np.log(np.divide(a, flow, out=np.full_like(a, np.nan), where=ok))
    lib = []
    for j in range(len(SITES)):
        x = t[:, j]
        finite = np.isfinite(x).all(axis=-1)
        v = q[:, FLOW[j]] if j in FLOW else np.zeros_like(x)
        finite &= np.isfinite(v).all(axis=-1)
        assert finite.sum() >= 12
        lib.append((x[finite], v[finite], context(f, j)[finite]))
    return lib


def context(f, j):
    # Seasonal state, most recent diurnal departure and projected trend.
    t = f["t_branch_blend"][:, j]
    level = f["t_mean"][:, j, 0]
    shift = f["t_hold"][:, j, 0] - level
    return np.column_stack([level, shift, t[:, -1] - level])


def variation(paths, lead):
    # Retiming shifts the temperature forecast by two days. Samples
    # beyond the endpoints are held, and no forecast reads beyond the 14-day horizon.
    return np.stack([np.interp(lead, np.arange(14), r) for r in paths])


def uncertainty(f, j, lib):
    x, y, h = lib[j]
    a = f["t_branch_blend"][:, j]
    b = f["flow_prior"][:, FLOW[j]] if j in FLOW else np.ones_like(a)
    q = context(f, j)
    # Distances use only prior-year scales and this forecast's launch state.
    scale = np.maximum(np.std(h, axis=0), 0.05)
    dist = np.nansum(((h[None] - q[:, None]) / scale) ** 2, axis=-1)
    picks = np.argsort(dist, axis=1, kind="stable")[:, : max(10, len(x) // 2)]

    def pair(dx, dy):
        # All arrays become (launch, scenario, lead).
        return a[:, None] + dx, b[:, None] * np.exp(dy)

    # The shuffle deliberately destroys joint dependence without shifting
    # either forecast marginal or the within-variable order of lead times.
    perm = np.random.default_rng(20261229 + j).permutation(len(x))
    yield "intact", pair(x, y)
    yield "shuffle", pair(x, y[perm])
    yield "center", pair(x - x.mean(0), y - y.mean(0))
    yield "reflect", pair(np.concatenate((x, -x)), np.concatenate((y, -y)))
    yield "recent", pair(x[picks], y[picks])
    idx = np.arange(14)
    ta, _ = pair(x, y)
    timer = np.concatenate(
        [
            ta - f["t_branch_blend"][:, None, j] + variation(a, idx + o)[:, None]
            for o in (-2, 0, 2)
        ],
        axis=1,
    )
    dt = timer - a[:, None]
    dq = np.tile(y, (3, 1))
    yield "timing", pair(dt, dq)
    yield (
        "symmetric_time",
        pair(np.concatenate((dt, -dt), axis=1), np.concatenate((dq, -dq))),
    )
