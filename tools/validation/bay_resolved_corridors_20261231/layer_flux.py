"""Recover bounded depth profiles on the existing common-width sections."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from depth_check import samples
from dual import flux, recover
from joint import cap_report, layer_section, make_limits, project, rewritten
from support_grid import bary


def locate(env, part):
    o = part.o
    units = SimpleNamespace(gate=np.ones(len(o.n), bool), n=o.n, sign=np.ones(len(o.n)))
    p = samples(env.data, env.t, units, part.s)
    y = p.piece
    j = y.edge
    nodes = part.s.nodes[j]
    # Use the original node order here. The subtriangle basis internally
    # uses counterclockwise order, regardless of the outer mesh order.
    weight = bary(y.point, env.data.fine.xy[nodes])
    change = (part.s.b - part.s.a)[j] * (y.length / part.s.L[j])[:, None]
    ensure(np.min(weight - 0.5 * abs(change)) > -1e-6, "weights outside common support")
    return SimpleNamespace(
        p=p,
        nodes=nodes,
        weight=weight,
        change=change,
        normal=o.n[j],
        depth=part.depth[j],
        section=part.route[j],
    )


def profile(env, part, q, frame):
    t = env.t
    sigma = env.data.sigma
    u, v = frame.u.astype(float), frame.v.astype(float)
    vel = np.stack([env.c * u - env.z * v, env.z * u + env.c * v], axis=-1)
    height = env.data.fine.bed + frame.level
    y = q.p.piece
    j = y.edge

    def value(x, weight):
        return np.einsum("...ki,ki->...k", x[..., q.nodes], weight)

    h = value(height, q.weight)
    dh = value(height, q.change)
    area = h * y.length
    ensure(np.min(area) > 0, "dry cut")
    raw = np.einsum("ski,ki->sk", vel[:, part.s.cell[j]], q.normal)
    unaltered = {}
    median = {}
    for name, c in frame.quality.items():
        mean = value(c, q.weight)
        dc = value(c, q.change)
        unaltered[name] = mean + dh * dc / (12 * h)
        median[name] = mean
        # Independently integrate the raw tracer product over the unsplit segment.
        s = part.s
        H = height[s.nodes]
        C = c[:, s.nodes]
        avg = 0.5 * (s.a + s.b)
        V = np.einsum("ski,ki->sk", vel[:, s.cell], part.o.n)
        product = np.sum(H * avg, axis=1) * np.sum(C * avg, axis=2)
        product += np.sum(H * (s.b - s.a), axis=1) * np.sum(C * (s.b - s.a), axis=2) / 12
        full = V * product * s.L
        check = np.stack([np.bincount(j, r) for r in area * raw * unaltered[name]])
        ensure(abs(full - check).max() < 1e-5, "tracer product conservation")
    x = make_limits(t, height, vel, sigma)
    info = cap_report(x)
    if info["disjoint"]:
        return None, info
    target = x.bounded.r[x.tr.i]
    joint = np.clip(target, np.maximum(x.tr.lo, sigma @ x.lo), np.minimum(x.tr.hi, sigma @ x.hi))
    corrected = project(x.raw, x.lo, x.hi, joint, sigma)
    info["active_primal"] = int(
        np.sum(x.agree & (x.mean * corrected < 0) & (abs(corrected) > 0.10 * x.tr.area))
    )
    columns = []
    worst = 0.0
    for k, vector in enumerate(vel):
        result = rewritten(t, recover(t, height, vector, "linear"), x.tr, corrected[k])
        worst = max(worst, result.error)
        columns.append(layer_section(t, result, q.p))
    source = np.stack(columns)
    summed = np.bincount(j, sigma @ source)
    reference = flux(part.operator, rewritten(t, x.bulk, x.tr, joint))
    err = abs(summed - reference)
    bulk = flux(part.operator, x.bounded)
    ensure(np.max(err) < 1e-6, "vertical additivity")
    info.update(
        vertex_m3_s=worst,
        max_integral_m3_s=float(np.max(err)),
        max_target_shift_m3_s=float(np.max(abs(summed - bulk))),
    )
    return SimpleNamespace(
        sigma=sigma,
        area=area,
        own={"source": raw, "joint": source / area},
        tracer={"source": unaltered, "joint": median},
    ), info


def groups(n, sigma, u):
    # Each matrix entry tells which group represents that layer and segment.
    idx = np.arange(len(sigma))[:, None]
    if isinstance(n, int):
        ensure(len(sigma) % n == 0, "equal-count partition")
        return np.broadcast_to(idx // (len(sigma) // n), u.shape)
    if n == "jump":
        cut = np.argmax(abs(np.diff(u, axis=0)), axis=0) + 1
    elif n == "shear":
        # Minimizing within-group variance is equivalent to maximizing
        # the product of the two masses and their squared mean difference.
        weight = np.cumsum(sigma)[:-1, None]
        first = np.cumsum(sigma[:, None] * u, axis=0)[:-1]
        resolved = (first - weight * (sigma @ u)) ** 2 / (weight * (1 - weight))
        cut = np.argmax(resolved, axis=0) + 1
    else:
        raise ValueError("unknown depth rule")
    return (idx >= cut).astype(int)


def compress(n, sigma, u):
    if n == len(sigma):
        return u
    g = groups(n, sigma, u)
    index = (g * u.shape[1] + np.arange(u.shape[1])).ravel()
    w = np.broadcast_to(sigma[:, None], u.shape)
    size = np.bincount(index, w.ravel())
    ensure(size.min() > 0, "empty group")
    avg = np.bincount(index, (u * w).ravel()) / size
    reduced = avg[index].reshape(u.shape)
    ensure(np.max(abs(sigma @ (reduced - u))) < 1e-9, "velocity conservation")
    return reduced
