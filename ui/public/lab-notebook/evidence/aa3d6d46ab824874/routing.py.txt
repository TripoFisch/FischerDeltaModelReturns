"""Study whether past travel times limit temperature influence between reaches."""

import numpy as np
from memory import RHO_CP, snapshot, stores
from network import HISTORY, connections, infer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


def exchange(net, water, ix):
    """Directional mean volume flux, positive row to column, no interval after issue."""
    steps = int(HISTORY / water.dt)
    assert steps * water.dt == HISTORY and ix >= steps
    used = slice(ix + 1 - steps, ix + 1)
    n = len(net.up)
    m = n + net.pools
    pools, nodes = np.asarray(net.openings, dtype=int).reshape((-1, 2)).T
    src = np.r_[np.arange(n), np.arange(n), n + pools]
    dst = m + np.r_[net.up, net.down, nodes]
    # A positive downstream flow enters the upper end and leaves the lower.
    # Opening discharge is positive into the pool. Orient all links outward.
    flow = water.flow[used]
    out = np.column_stack((-flow[:, :, 0], flow[:, :, 1], -water.opening_flow[used]))
    q = np.maximum(out, 0.0).mean(axis=0, dtype=float)
    rev = np.maximum(-out, 0.0).mean(axis=0, dtype=float)
    size = m + net.nodes
    a = csr_matrix((np.r_[q, rev], (np.r_[src, dst], np.r_[dst, src])), shape=(size, size))
    a.eliminate_zeros()
    adj = connections(net, water, ix)
    gap = a + a.T - adj
    if np.max(abs(gap.data), initial=0.0) > 1e-6 * max(1.0, adj.max()):
        raise ValueError("Channel exchange mismatch")
    return adj, a


def paths(flow, volumes, indices, adverse=False):
    """Time from donor centers to receiving water centers on open directions."""
    i, j = flow.nonzero()
    k = np.minimum(i, j)
    assert np.all((k < len(volumes)) & (np.maximum(i, j) >= len(volumes)))
    q = np.asarray(flow[i, j]).ravel()
    against = np.asarray(flow[j, i]).ravel()
    wet = volumes[k] > 0
    seconds = 0.5 * volumes[k] / q
    if adverse:
        seconds *= np.maximum(against - q, 0.0) / (against + q)
    if not np.isfinite(seconds).all():
        raise ValueError("Invalid travel times")
    # Explicit zeros in a sparse graph are open zero-cost links.
    links = csr_matrix((seconds[wet], (i[wet], j[wet])), shape=flow.shape)
    return dijkstra(links, directed=True, indices=indices)[:, : len(volumes)]


def attenuate(adj, flow, v, anchors):
    """Carry a separate harmonic influence for each donor, then attenuate it."""
    x = np.array([a for a, _, _ in anchors], int)
    y = np.array([b for _, b, _ in anchors])
    assert len(set(x)) == len(anchors) >= 2
    t = paths(flow, v, x)
    reverse = paths(flow, v, x, True)
    basis = np.array(
        [
            infer(adj, v, [(a, float(i == j), side) for i, (a, _, side) in enumerate(anchors)], "D")
            for j in range(len(anchors))
        ]
    )
    np.testing.assert_allclose(y @ basis, infer(adj, v, anchors, "D"), atol=1e-7, rtol=0.0)
    if basis.min() < -1e-7 or basis.sum(axis=0).max() > 1.0 + 1e-7:
        raise ValueError("Unbounded donor basis")
    w = np.exp(-t / HISTORY)
    # Relative contributions average only arrivals. Keep the nearest decay.
    denominator = w.sum(axis=0)
    u = np.divide(y @ w, denominator, out=np.zeros_like(denominator), where=denominator > 0) * w.max(axis=0)
    u[x] = y
    fields = {"T": y @ (basis * w), "U": u, "V": y @ (basis * np.exp(-reverse / HISTORY))}
    for change in fields.values():
        np.testing.assert_allclose(change[x], y, rtol=0.0, atol=1e-9)
        assert np.isfinite(change).all() and np.max(abs(change)) <= np.max(abs(y)) + 1e-7
    return fields, t


def apply(net, control, volumes, change):
    """Add heat only to wet channels and pools, without changing water."""
    tr = snapshot(control)
    tr.c += np.where(tr.v > 0, change[net.channel_of], 0.0)
    tr.cp += np.where(tr.vp > 0, change[len(net.up) :], 0.0)
    maximum = float(np.max(abs(change)))
    if maximum > 3 or any(
        not np.isfinite(c).all() or np.any((v > 0) & ((c < -2) | (c > 45))) for c, v in stores(tr)
    ):
        return None, {"peak": maximum, "skipped": "safety limit"}
    amount = float(volumes @ change)
    rel = abs(tr.mass() - control.mass() - amount) / max(1.0, abs(control.mass()))
    assert rel < 1e-12
    return tr, {"peak": maximum, "adjustment_J": amount * RHO_CP, "relative_update_error": rel}
