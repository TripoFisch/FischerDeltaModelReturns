"""Depth-aware time polynomial of a common offshore water transfer."""

from types import SimpleNamespace

import numpy as np
from cones import solution
from edge_profile import trace
from lifting import dot, lift, rotate
from operators import divide, face_data, forcing, pressure
from project import Rejected
from receipts import require
from turn import diagnostics, target


def endpoint(g, grids, i):
    f = face_data(g, i)
    try:
        F, delta, info = solution(g, f, i, grids)
        route = "sufficient"
    except Rejected:
        F, delta, info = solution(g, f, i, grids, exact=True)
        route = "exact"
    profile = target(g, f, i, F, 1.0, True)
    r = lift(g, f, i, F, delta, grids, target_override=profile) | info | diagnostics(g, f, F, delta)
    require(r["screen"] and r["water"] and r["forbidden"] == 0, "unverified endpoint")
    a, b, y, z, _ = trace(g, f, i, F)
    components = []
    for block, base in zip(grids, (y, z), strict=True):
        change, derivative, _ = block.vector(g, f, F, delta, profile - base)
        c = block.reach
        h = (c.mesh.depth + c.state[i, 2])[c.mesh.tri]
        vel = c.state[i, :2].T[c.mesh.tri]
        gradient = np.einsum("tni,tnj->tij", vel, block.grad)
        dh = np.einsum("tn,tnj->tj", h, block.grad)
        components.append(
            SimpleNamespace(
                h=h,
                vel=vel,
                grad=gradient,
                dh=dh,
                motion=change,
                slope=derivative,
                dry=h.min(1) <= 0,
                speed=float(np.max(np.linalg.norm(vel, axis=2))),
                shear=float(np.linalg.norm(gradient, axis=(1, 2)).max()),
            )
        )
    return SimpleNamespace(
        report=r,
        f=f,
        F=F,
        delta=delta,
        grids=components,
        faces=(a, b),
        raw=(y, z),
        profile=profile,
        route=route,
    )


def product(h, u):
    return np.column_stack((h * u, h.mean(1) * u.mean(1)))


def integral(v, L):
    return (v[:, 0] + 4 * v[:, 2] + v[:, 1]) * L / 6


def balance(g, f, delta):
    extra = g.B @ delta - np.bincount(g.receive.owner, weights=f.offset, minlength=g.count)
    return float(np.max(abs(extra))), float(abs(delta[g.open].sum() - f.offset.sum()))


def bubble(g, grids, a, b):
    """Remove only the product defect left by linear interpolation of hourly corrections."""
    L = g.join.L
    raw = [-0.25 * product(v.h - u.h, v.n - u.n) for u, v in zip(a.faces, b.faces, strict=True)]
    bay, coast = [integral(q, L) for q in raw]
    f = SimpleNamespace(bay=bay, coast=coast, offset=bay - coast)
    section = 0.5 * (a.f.x.area + b.f.x.area)
    k = section / a.f.x.ds
    rb = a.f.x.ds[g.pair] / section[g.pair]
    rc = a.f.z.ds / (0.5 * (a.f.z.area + b.f.z.area))
    k[g.pair] = 1 / (rb + rc)
    F0 = (bay * rb + coast * rc) / (rb + rc)
    dry = np.r_[*(x.dry | y.dry for x, y in zip(a.grids, b.grids, strict=True)), False]
    frozen = a.f.frozen & b.f.frozen
    k[frozen | dry[g.owners] | dry[g.neighbors]] = 0.0
    require(np.all(k[g.pair] > 0), "wet connection lost")
    delta = pressure(g, k, forcing(g, f, F0))
    F = F0 + delta[g.pair]
    delta[g.pair] = F - bay
    profile = raw[1] + ((F - coast) / L)[:, None]
    values = []
    rate, outer = balance(g, f, delta)
    gate = 0.0
    spatial = 0.0
    for j, (block, original) in enumerate(zip(grids, raw, strict=True)):
        change, derivative, checks = block.vector(g, f, F, delta, profile - original)
        values.append((change, derivative))
        spatial = max(spatial, checks["nonjoin"], checks["seam"])
        if j == 0:
            gate = float(np.max(abs(change[g.inside])))
    # Independent midpoint and quarter checks on water products, before and after.
    sample = 0.0
    for u in (0.25, 0.5, 0.75):
        scale = 4 * u * (1 - u)
        aim = (1 - u) * a.profile + u * b.profile + scale * profile
        for j, (x, y) in enumerate(zip(a.faces, b.faces, strict=True)):
            untreated = product((1 - u) * x.h + u * y.h, (1 - u) * x.n + u * y.n)
            restored = (
                untreated
                + (1 - u) * (a.profile - a.raw[j])
                + u * (b.profile - b.raw[j])
                + scale * (profile - raw[j])
            )
            sample = max(sample, float(np.max(abs(restored - aim) * L[:, None])))
    require(np.max(abs(integral(profile, L) - F)) < 1e-6, "incorrect interval profile")
    mask = a.f.fast & b.f.fast
    switching = a.f.fast ^ b.f.fast
    rates = np.stack((a.delta, 0.5 * (a.delta + b.delta) + 2 * delta, b.delta))
    areas = np.stack((a.f.x.area, section, b.f.x.area))
    speeds = divide(abs(rates), areas)
    stable = float(np.max(speeds[:, mask], initial=0.0))
    dynamic = float(np.max(speeds[:, switching], initial=0.0))
    cell = max(a.report["cell"], b.report["cell"]) + rate
    ocean = max(a.report["ocean"], b.report["ocean"]) + outer
    endpoint_error = max(
        max(x.report[k][v] for k in ("bay", "coast") for v in ("nonjoin", "seam")) for x in (a, b)
    )
    # Convert normal residual at endpoints and midpoint to its mixed quadratic
    # spatial coefficient. The temporal Bernstein middle control contains twice the bubble.
    trace_bound = 3 * (endpoint_error + 2 * spatial)
    stats = {
        "cell": cell,
        "ocean": ocean,
        "boundary": trace_bound,
        "independent": sample,
        "stable": stable,
        "dynamic": dynamic,
        "stable_count": int(mask.sum()),
        "changing_count": int(switching.sum()),
        "gate": gate,
        "pulse": float(abs(delta).max()),
    }
    stats["closure"] = bool(
        max(cell, ocean, trace_bound, sample) <= 1e-6 and max(gate, stable) < 1e-9
    )
    return values, stats


def product_time(q, h):
    """Temporal cubic Bernstein coefficients of a quadratic times an affine term."""
    return [
        q[0] * h[0],
        (2 * q[1] * h[0] + q[0] * h[1]) / 3,
        (q[2] * h[0] + 2 * q[1] * h[1]) / 3,
        q[2] * h[1],
    ]


def bilinear(x, y):
    return (x[0] * y[0], 0.5 * (x[0] * y[1] + x[1] * y[0]), x[1] * y[1])


def temporal_terms(a, b, v):
    return [a, 0.5 * (a + b) + 2 * v, b]


def halves(v):
    left = [v[0]]
    right = [v[-1]]
    while len(v) > 1:
        v = 0.5 * (v[:-1] + v[1:])
        left.append(v[0])
        right.append(v[-1])
    return np.stack(left), np.stack(right[::-1])


def bound(x, y, limit, depth=4):
    """Convex hull of positive rational controls; bisect only unresolved coefficients."""
    require(np.min(y, initial=1.0) > 0 and limit > 0, "unsupported Bernstein depth")
    rate = np.linalg.norm(x, axis=-1) / y
    upper = np.max(rate, axis=0)
    bad = upper > limit
    if not np.any(bad) or not depth:
        return float(np.max(upper, initial=0.0))
    parts = zip(halves(x[:, bad]), halves(y[:, bad]), strict=True)
    return max(
        float(np.max(upper[~bad], initial=0.0)), *(bound(p, q, limit, depth - 1) for p, q in parts)
    )


def joined(a, b, normal, scale):
    from lifting import bern2, elevate

    # Spatial and temporal degree three of the numerator.
    def multiply(p, h):
        return [
            elevate(p[0], h[0]),
            (2 * elevate(p[1], h[0]) + elevate(p[0], h[1])) / 3,
            (elevate(p[2], h[0]) + 2 * elevate(p[1], h[1])) / 3,
            elevate(p[2], h[1]),
        ]

    ta = [bern2(dot(v, rotate(normal)[:, None, :])) for v in a.p]
    tb = [bern2(dot(v, rotate(normal)[:, None, :])) for v in b.p]
    left = multiply(ta, b.h)
    right = multiply(tb, a.h)
    denom = multiply([bern2(z) for z in (a.z[0], 0.5 * (a.z[0] + a.z[1]), a.z[1])], b.h)
    return bound((np.stack(left) - np.stack(right))[..., None], np.stack(denom), scale) / scale
