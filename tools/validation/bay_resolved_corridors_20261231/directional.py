"""Volume, tracer and signed normal transfer on a connected pressure partition."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from dual_balance import medians
from scipy import sparse


def reduce_layers(y, count):
    n = y.shape[0]
    ensure(n % count == 0, "unsupported vertical count")
    if count == n:
        return y
    return y.reshape(count, n // count, -1).sum(axis=1)


def orientation(g, x):
    L, R = x.ends.T
    n = len(L)
    owner = sparse.csr_matrix(
        (np.r_[np.ones(n), -np.ones(n)], (np.r_[L, R], np.tile(np.arange(n), 2))),
        shape=(len(g.area), n),
    )
    contact_signed = x.operator
    contact = abs(contact_signed)
    sign = np.sign(x.k - x.j)
    ensure(np.all(contact_signed @ sign == contact.sum(axis=1).A1), "inconsistent pair signs")
    return SimpleNamespace(left=L, right=R, owner=owner, links=contact, sign=sign)


def water(env, g, x, o, r):
    t = env.t
    i = x.idx
    h = env.data.fine.bed + r.level
    u, v = r.u.astype(float), r.v.astype(float)
    vel = np.stack((env.c * u - env.z * v, env.z * u + env.c * v), axis=-1)
    sigma = env.data.sigma
    first = h[t.node[i]]
    last = h[t.node[t.next[i]]]
    centre = h[t.p[t.cell[i]]].mean(1)
    mid = 0.5 * (first + last)
    side = 0.5 * (mid + centre)
    area = x.lines.L * side
    speed = np.einsum("eki,ki->ek", vel[:, t.cell[i]], x.lines.n) * o.sign
    layer = speed * (sigma[:, None] * area)
    gross = o.links @ np.sum(abs(layer), axis=0)
    net = o.links @ np.sum(layer, axis=0)
    divergence = o.owner @ net
    target = g.G @ medians(env, h, np.einsum("k,kij->ij", sigma, vel), "linear")
    error = float(np.max(abs(divergence - target)))
    ensure(error < 1e-6, "grouped water budget")
    result = {}
    for count in (1, 2, 4, 20):
        q = reduce_layers(layer, count)
        gross_vertical = o.links @ np.sum(abs(q), axis=0)
        merged = (o.links @ q.T).T
        positive = (o.links @ np.maximum(q, 0).T).T
        negative = (o.links @ np.minimum(q, 0).T).T
        ensure(
            np.max(abs(positive + negative - merged)) < 1e-6
            and np.max(abs((positive - negative).sum(0) - gross_vertical)) < 1e-6
            and np.max(abs(net - merged.sum(0))) < 1e-6,
            "nonconservative pair",
        )
        result[count] = {"vertical": gross_vertical, "link": np.sum(abs(merged), axis=0)}
    ensure(np.max(abs(result[20]["vertical"] - gross)) < 1e-6, "lost original direction")
    return SimpleNamespace(
        closure=error,
        area=area,
        net=net,
        gross=gross,
        layer=layer,
        rates=result,
        height=h,
        side=side,
        change=centre - mid,
    )


def stencil(env, g, x, o, w):
    vertex = w.height * env.t.dual_area
    volume = g.G @ vertex
    mean = (g.G @ (vertex[:, None] * env.data.fine.xy)) / volume[:, None]
    delta = mean[o.right] - mean[o.left]
    width = x.lines.L
    weight = (o.links @ width) / np.sum(delta**2, axis=1)
    ensure(np.all(np.isfinite(weight)), "coincident water centres")
    M = np.einsum("ki,kj->kij", delta, delta) * weight[:, None, None]
    gram = (abs(o.owner) @ M.reshape(-1, 4)).reshape(-1, 2, 2)
    eigen = np.linalg.eigvalsh(gram)
    valid = eigen[:, 0] > 1.0e-10 * eigen[:, 1]
    inverse = np.zeros_like(gram)
    inverse[valid] = np.linalg.inv(gram[valid])
    # Depth-weighted location on the median. For an affine reconstruction this
    # evaluates the exact depth-weighted scalar integral along the segment.
    position = (
        x.lines.points.mean(1)
        + (w.change / (12 * w.side))[:, None] * np.diff(x.lines.points, axis=1)[:, 0]
    )
    return SimpleNamespace(
        vertex=vertex,
        volume=volume,
        mean=mean,
        gradient=delta * weight[:, None],
        inverse=inverse,
        bad=int(np.sum(~valid)),
        position=position,
    )


def reference(env, x, w, C):
    t = env.t
    i = x.idx
    mid = 0.5 * (C[:, t.node[i]] + C[:, t.node[t.next[i]]])
    centre = C[:, t.p[t.cell[i]]].mean(2)
    return 0.5 * (mid + centre) + (centre - mid) * w.change / (12 * w.side)


def reconstruction(x, o, st, C):
    L, R = o.left, o.right
    low = C.copy()
    high = C.copy()
    for j, k in ((L, R), (R, L)):
        np.minimum.at(low, j, C[k])
        np.maximum.at(high, j, C[k])
    difference = C[R] - C[L]
    rhs = abs(o.owner) @ (difference[:, None] * st.gradient)
    grad = np.einsum("kij,kj->ki", st.inverse, rhs)
    beta = np.ones(len(C))
    estimates = []
    for ids in (L[x.link], R[x.link]):
        delta = np.einsum("ki,ki->k", grad[ids], st.position - st.mean[ids])
        cap = np.where(delta >= 0, high[ids] - C[ids], C[ids] - low[ids])
        bound = np.divide(cap, abs(delta), out=np.ones_like(delta), where=abs(delta) > 0)
        np.minimum.at(beta, ids, bound)
        estimates.append((ids, delta))
    support = []
    for ids, delta in estimates:
        value = C[ids] + beta[ids] * delta
        ensure(np.all((value >= low[ids] - 1e-8) & (value <= high[ids] + 1e-8)), "unbounded donor")
        support.append(value)
    return support


def scalar(env, g, x, o, w, st, field):
    C = field.astype(float)
    sigma = env.data.sigma
    layer = reference(env, x, w, C)
    ref = o.links @ np.sum(w.layer * layer, axis=0)
    current = (g.G @ (C.T * st.vertex[:, None])).T / st.volume
    mean = sigma @ current
    anomaly = ref - w.net * 0.5 * (mean[o.left] + mean[o.right])
    variants = {}
    for count in (1, 2, 4, 20):
        q = reduce_layers(w.layer, count)
        c = (
            reduce_layers(current * sigma[:, None], count)
            / sigma.reshape(count, -1).sum(1)[:, None]
        )
        net = (o.links @ q.T).T
        left, right = c[:, o.left], c[:, o.right]
        donor = net * np.where(net >= 0, left, right)
        centred = 0.5 * net * (left + right)
        paired = (o.links @ np.maximum(q, 0).T).T * left + (o.links @ np.minimum(q, 0).T).T * right
        limited = np.zeros(len(ref))
        for depth in range(count):
            ca, cb = reconstruction(x, o, st, c[depth])
            limited += o.links @ (q[depth] * np.where(q[depth] >= 0, ca, cb))
        variants[count] = {
            "donor": donor.sum(0),
            "centred": centred.sum(0),
            "opposed": paired.sum(0),
            "limited": limited,
        }
    return SimpleNamespace(reference=ref, anomaly=anomaly, variants=variants)
