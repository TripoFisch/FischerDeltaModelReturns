"""Recover vertical exchange from horizontal pressure-volume transfers."""

from types import SimpleNamespace

import numpy as np
from acquire import SUPPORT, ensure
from directional import orientation, reduce_layers
from dual_links import paths
from march_inputs import BLOCK, FIELDS, MAX_CFL
from receipt_grid import step


def shafts(o, directed, sigma):
    # o.owner is +1 at the first owner and -1 at the second.
    outward = (o.owner @ (directed[:, 0] - directed[:, 1]).T).T
    wanted = sigma[:, None] * outward.sum(0)
    # Positive interface rate leaves the shallower layer. No rate through
    # the surface or bottom. The last layer supplies an independent check.
    flux = np.cumsum(wanted - outward, axis=0)[:-1]
    restored = outward.copy()
    restored[:-1] += flux
    restored[1:] -= flux
    error = float(np.max(abs(restored - wanted)))
    ensure(error < 1e-6, "vertical water balance")
    return flux, error


def momentum(p, n):
    e = p.env
    x = paths(e, p.g)
    o = orientation(p.g, x)
    ensure(
        np.array_equal(o.left, p.o.left) and np.array_equal(o.right, p.o.right), "changed ownership"
    )
    sigma = e.data.sigma
    fractions = sigma.reshape(n, -1).sum(1)
    vel = []
    t = e.t
    i = x.idx
    a = t.node[i]
    b = t.node[t.next[i]]
    for k in range(13):
        frame = step(p.a, e.data, SUPPORT[k])
        # Keep sigma in the projected momentum. Multiplying by the local
        # whole depth below then gives signed transfer in each layer.
        u, v = [reduce_layers(sigma[:, None] * z, n) for z in (frame.u, frame.v)]
        u, v = e.c * u - e.z * v, e.z * u + e.c * v
        vel.append((u[:, t.cell[i]] * x.lines.n[:, 0] + v[:, t.cell[i]] * x.lines.n[:, 1]) * o.sign)
    rows = []
    current = []
    maximum = 0.0
    twin = 0.0
    for k in range(25):
        j = k // 2
        level = e.cases[j].z
        component = vel[j]
        if k % 2:
            level = 0.5 * (level + e.cases[j + 1].z)
            component = 0.5 * (component + vel[j + 1])
        h = e.data.fine.bed + level
        width = 0.5 * (0.5 * (h[a] + h[b]) + h[t.p[t.cell[i]]].mean(1)) * x.lines.L
        rate = component * width
        pair = np.stack(
            [(o.links @ np.maximum(rate, 0).T).T, (o.links @ np.maximum(-rate, 0).T).T], axis=1
        )
        gross = pair.sum(axis=0)
        diff = np.max(abs(gross[0] - gross[1] - p.Q[k, 0] + p.Q[k, 1]))
        maximum = max(maximum, float(diff))
        ensure(diff < 1e-6, "vertical average changed signed transfer")
        flux, error = shafts(o, pair, fractions)
        twin = max(twin, error)
        rows.append(pair.transpose(1, 0, 2).reshape(2, -1))
        current.append(flux.ravel())
    return np.stack(rows), np.stack(current), fractions, maximum, twin


def stacked(p, data, vertical):
    paired, flux, sigma, maximum, twin = data
    n = len(sigma)
    columns = len(p.g.area)
    L = np.concatenate([p.o.left + j * columns for j in range(n)])
    R = np.concatenate([p.o.right + j * columns for j in range(n)])
    Q = paired
    if vertical:
        i = np.arange((n - 1) * columns)
        L = np.r_[L, i]
        R = np.r_[R, i + columns]
        Q = np.concatenate(
            (paired, np.stack([np.maximum(flux, 0), np.maximum(-flux, 0)], axis=1)), axis=2
        )
    V = (p.V[:, None, :] * sigma[None, :, None]).reshape(len(p.V), -1)
    # Conservative upper bound on incoming volume within each time interval.
    upper = np.maximum(Q[:-1], Q[1:])
    size = V.shape[1]
    rate = np.stack(
        [np.bincount(R, r[0], minlength=size) + np.bincount(L, r[1], minlength=size) for r in upper]
    )
    cfl = BLOCK * rate / np.minimum(V[:-1], V[1:])
    counts = np.maximum(1, np.ceil(cfl.max(axis=1) / MAX_CFL).astype(np.int64))
    net = Q[:, 0] - Q[:, 1]
    divergence = np.stack(
        [np.bincount(L, r, minlength=size) - np.bincount(R, r, minlength=size) for r in net]
    )
    residual = np.diff(V, axis=0) + BLOCK * 0.5 * (divergence[1:] + divergence[:-1])
    r = residual.reshape(len(residual), n, columns)
    budget = float(np.max(abs(r.sum(1) - p.residual) / p.V[0]))
    ensure(budget < 1e-9, "changed column ledger")
    profile = float(np.max(abs(r - sigma[None, :, None] * p.residual[:, None, :]) / p.V[0]))
    if vertical:
        ensure(profile < 1e-9, "unresolved layer storage")
    info = {
        "layers": n,
        "active": vertical,
        "steps": int(counts.sum()),
        "max_courant": float(np.max(cfl / counts[:, None])),
        "peak_signed_change_m3_s": maximum,
        "max_vertical_m3_s": twin,
        "max_column_relative": budget,
        "layer_discrepancy_relative": profile,
        "required_vertical_gross_m3_s": float(np.mean(abs(flux).sum(1))),
        "absolute_volume_m3": float(abs(r).sum()),
    }
    return SimpleNamespace(
        o=SimpleNamespace(left=L, right=R),
        Q=Q,
        V=V,
        counts=counts,
        sigma=sigma,
        info=info,
        residual=residual,
    )


def property_at(p, n, k):
    frame = step(p.a, p.env.data, SUPPORT[k])
    ensure(np.array_equal(frame.level, p.env.cases[k].z), "other water surface")
    e = p.env
    sigma = e.data.sigma
    w = sigma.reshape(n, -1).sum(1)
    amount = (e.data.fine.bed + frame.level) * e.t.dual_area
    fields = []
    for name in FIELDS:
        groups = reduce_layers(sigma[:, None] * frame.quality[name], n) / w[:, None]
        q = (p.g.G @ (groups * amount).T).T / p.V[2 * k]
        fields.append(q.ravel())
    return np.stack(fields)


def collapse(c, sigma):
    return np.einsum("k,dki->di", sigma, c.reshape((len(c), len(sigma), -1)))
