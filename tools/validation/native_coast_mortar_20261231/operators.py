"""Finite-volume edge operators with separate Bay and coastal normals."""

from types import SimpleNamespace

import numpy as np
from graph import combine, frame, moments
from receipts import require
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve


def divide(a, b):
    return np.divide(
        a, b, out=np.zeros(np.broadcast_shapes(np.shape(a), np.shape(b))), where=b != 0
    )


def face_data(g, i):
    x = moments(combine([frame(p, i) for p in g.parts]), g.cap[i])
    z = moments(frame(g.receive, i).flip(g.swap), g.cap[i])
    b = g.pair
    lengths = np.concatenate([p.L for p in g.parts])
    require(
        np.array_equal(lengths[b], g.receive.L) and np.all(x.area[b] > 0) and np.all(z.area > 0),
        "dry or unmatched interface",
    )
    a = len(g.parts[0].L)
    d = len(g.parts[1].L)
    require(a + d == b.start, "interior blocks")
    speed = divide(x.net, x.area)
    h = x.area / lengths
    fast = np.zeros(len(h), bool)
    for sl in (slice(0, a), slice(a, a + d)):
        wet = x.area[sl] > 0
        deep = wet & (h[sl] >= np.median(h[sl][wet]))
        fast[sl] = deep & (abs(speed[sl]) >= np.quantile(abs(speed[sl][deep]), 0.75))
    gate = np.zeros_like(fast)
    gate[:a] = g.inside[g.owners[:a]] | g.inside[g.neighbors[:a]]
    return SimpleNamespace(
        x=x,
        z=z,
        a=a,
        d=d,
        L=lengths,
        speed=speed,
        h=h,
        fast=fast,
        gate=gate,
        frozen=gate | fast,
        bay=x.net[b].copy(),
        coast=z.net.copy(),
        offset=x.net[b] - z.net,
        coast_speed=z.net / z.area,
        ocean=x.net[g.open].sum(),
        coast_depth=z.area / lengths[b],
        head=(x.h[b] - z.h).mean(1),
    )


def pressure(g, k, b):
    """Solve only the connected wet support. A closed component needs zero net load."""
    active = k > 0
    require(np.isfinite(k).all() and np.all(k >= 0), "negative conductance")
    d = g.B[:, active]
    A = (d.multiply(k[active]) @ d.T).tocsc()
    n, group = connected_components(A, directed=False)
    exposed = np.bincount(group[g.owners[g.open]], weights=k[g.open], minlength=n)
    load = np.bincount(group, weights=b, minlength=n)
    stranded = np.max(abs(load[exposed == 0]), initial=0.0)
    if stranded > 1e-6:
        raise Stranded(stranded)
    gauge = np.zeros(g.count)
    _, first = np.unique(group, return_index=True)
    gauge[first[exposed == 0]] = 1.0
    free = gauge == 0
    p = np.zeros(g.count)
    C = A[free, :][:, free]
    p[free] = spsolve(C, b[free], permc_spec="MMD_AT_PLUS_A")
    require(np.isfinite(p).all(), "bad pressure")
    delta = (g.B.T @ p) * k
    return delta


class Stranded(ValueError):
    def __init__(self, load):
        super().__init__("unbalanced closed component")
        self.load = float(load)


def common(g, f, mode):
    """Preferred shared transfer and mobile-face conductance."""
    b = g.pair
    x, z = f.x, f.z
    k = x.area / x.ds
    k[b] = 0.0
    if mode == "bay":
        k[: f.a] = 0.0
        base = f.bay.copy()
    elif mode in ("impedance", "wave"):
        yb = f.L[b] * np.sqrt(9.81 * f.h[b])
        yc = f.L[b] * np.sqrt(9.81 * f.coast_depth)
        admittance = 1 / (1 / yb + 1 / yc)
        pressure_head = f.head if mode == "wave" else 0.0
        base = admittance * (f.bay / yb + f.coast / yc + pressure_head)
        base += admittance * ((f.bay.sum() - base.sum()) / admittance.sum())
    elif mode in ("joint", "protected"):
        rb = x.ds[b] / x.area[b]
        rc = z.ds / z.area
        k[b] = 1 / (rb + rc)
        base = k[b] * (rb * f.bay + rc * f.coast)
        if mode == "protected":
            k[f.frozen] = 0.0
    else:
        raise ValueError("unknown interface")
    return base, k


def forcing(g, f, F):
    # Outward change on the Bay side is F-B. On the coast it is C-F.
    return np.bincount(
        np.r_[g.join.owner, g.receive.owner],
        weights=np.r_[f.bay - F, F - f.coast],
        minlength=g.count,
    )


def solve(g, f, mode):
    base, k = common(g, f, mode)
    delta = pressure(g, k, forcing(g, f, base))
    F = base + delta[g.pair]
    delta[g.pair] = F - f.bay
    return F, delta


def control(g, f):
    b = g.pair
    x, z = f.x, f.z
    L = f.L[b]
    numeric = f.offset
    middle = L * (x.h[b].mean(1) * x.n[b].mean(1) - z.h.mean(1) * z.n.mean(1))
    return {
        "net": float(numeric.sum()),
        "net_mid": float(middle.sum()),
        "face_mse": float(np.mean(numeric**2)),
        "midpoint_mse": float(np.mean(middle**2)),
        "absolute": float(abs(numeric).sum()),
        "max_face": float(abs(numeric).max()),
        "bay_net": float(f.bay.sum()),
        "coast_net": float(f.coast.sum()),
        "bay_gross": float(x.q[b].sum()),
        "coast_gross": float(z.q.sum()),
        "opposed": int((f.bay * f.coast < 0).sum()),
        "area_min": float(min(x.area[b].min(), z.area.min())),
        "head_max": float(abs(f.head).max()),
        "head_range": float(np.ptp(f.head)),
        "salt": float(np.sum(x.salt[b, 0] - x.salt[b, 1] - z.salt[:, 0] + z.salt[:, 1])),
        "temp": float(np.sum(x.temp[b, 0] - x.temp[b, 1] - z.temp[:, 0] + z.temp[:, 1])),
        "reverse_bay": int(np.all(x.q[b] > 0, axis=1).sum()),
        "reverse_coast": int(np.all(z.q > 0, axis=1).sum()),
        "nominal_peak": float(max(abs(f.speed).max(), abs(f.coast_speed).max())),
        "channel_count": int(f.fast.sum()),
        "gate_count": int(f.gate.sum()),
    }


def donor(g, f, streams):
    x, z = f.x, f.z
    # Directional donor mean obtained by exact integration, never inferred from receiver.
    volume = np.column_stack((x.q[g.pair, 0], z.q[:, 1]))
    missing = (volume <= 0) & (streams > 1e-8)
    result = {"missing": int(missing.sum()), "unserved": float(streams[missing].sum())}
    result["new_gross"] = float(streams.sum())
    for key in ("salt", "temp"):
        incoming = np.column_stack((getattr(x, key)[g.pair, 0], getattr(z, key)[:, 1]))
        value = divide(incoming, volume) * streams
        result[key + "_served"] = float(value[:, 0].sum() - value[:, 1].sum())
    return result


def diagnose(g, f, F, delta, streams=None):
    x, z = f.x, f.z
    b = g.pair
    coast = F - f.coast
    # B has F-B in its joined columns, but coastal cells receive F-C.
    extra = g.B @ delta - np.bincount(g.receive.owner, weights=f.offset, minlength=g.count)
    ocean = delta[g.open].sum() - f.offset.sum()
    shared = float(max(abs(f.bay + delta[b] - F).max(), abs(f.coast + coast - F).max()))
    cell = float(abs(extra).max())
    join = float(abs(delta[b].sum()))
    dry = float(np.max(abs(delta[~x.wet]), initial=0.0))
    u = divide(delta, x.area)
    v = coast / z.area
    prior = max(abs(f.speed).max(), abs(f.coast_speed).max())
    post = max(abs(f.speed + u).max(), abs(f.coast_speed + v).max())
    rev = (abs(f.speed) > 0.1) & ((f.speed + u) * f.speed < 0)
    rcv = (abs(f.coast_speed) > 0.1) & ((f.coast_speed + v) * f.coast_speed < 0)
    fast = float(np.max(abs(u[f.fast]), initial=0.0))
    gate = float(np.max(abs(u[f.gate]), initial=0.0))
    freeze = bool(max(fast, gate) <= 1e-9 and not np.any(rev & f.frozen))
    closure = bool(max(shared, cell, join, abs(ocean), dry) <= 1e-6)
    if streams is None:
        streams = np.column_stack((np.maximum(F, 0), np.maximum(-F, 0)))
    require(
        np.all(streams >= 0) and np.max(abs(streams[:, 0] - streams[:, 1] - F)) <= 1e-6,
        "stream mismatch",
    )
    scalars = donor(g, f, streams)
    revseam = int(rev[b].sum() + rcv.sum())
    kinetic = float((delta * u * x.ds).sum() + (coast * v * z.ds).sum())
    relative = post / prior
    return dict(
        cell=cell,
        shared=shared,
        ocean=float(abs(ocean)),
        join=join,
        dry=dry,
        gate=gate,
        fast=fast,
        peak=float(relative),
        speed=float(max(abs(u).max(), abs(v).max())),
        edit_mse=float((u @ u + v @ v) / (len(u) + len(v))),
        rms_join_edit=float(np.sqrt((u[b] @ u[b] + v @ v) / (2 * len(F)))),
        bay_rms=float(np.sqrt(np.mean(u[: f.a] ** 2))),
        coastal_rms=float(np.sqrt(np.mean(u[f.a : f.a + f.d] ** 2))),
        energy=kinetic,
        reversals=int(rev.sum() + rcv.sum()),
        seam_reversals=revseam,
        freeze=freeze,
        closure=closure,
        velocity=bool(freeze and relative <= 1.01),
        physical=bool(freeze and closure and relative <= 1.01 and not scalars["missing"]),
        **scalars,
    )
