"""Independent, conservative water partition from a bank-resolving potential.

The port flux in each snapshot is supplied by the one-dimensional water
model. The steady diagnostic provides no back reaction to the momentum
solution. Depth weights are a stress on flow resistance, not new soundings.
"""

import os, sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu, spsolve_triangular
from scipy.ndimage import label
from bank_volume import gate, vectors
from sherman import save, SCR
from coupled import history

PORTS = (50, 51, 283, 284)


def faces(c):
    w, _, g, i, last, *_ = history(c)[0]
    cols = np.array([g.channel_ids.index(n) for n in PORTS])
    f = w.flow[i + 1 : last + 1, cols].astype(float)
    change = w.volume[i:last, cols].astype(float)
    q = np.column_stack([f[:, 0, 1], -f[:, 1, 0], f[:, 2, 1], -f[:, 3, 0]])
    assert set(
        [
            g.node_ids[k]
            for k in [
                g.net.down[cols[0]],
                g.net.up[cols[1]],
                g.net.down[cols[2]],
                g.net.up[cols[3]],
            ]
        ]
    ) == {461}
    return q, change / g.net.length[cols], g.dt


def footprint(stride, depth):
    wet, z, rgb, i, j = gate()
    # Stop east of the tip and west of the bridge shadow. The north
    # edge crosses the returning marsh arm before its first sharp bend.
    # The west edge intersects both sides of the island. No south gate.
    sl = np.s_[i - 38 : i + 148 : stride, j - 92 : j + 81 : stride]
    raw = wet[sl]
    labels, count = label(raw)
    m = labels == labels[38 // stride, 92 // stride]
    assert np.all(raw[m]) and not m[-1].any()
    r, c = np.indices(m.shape)
    x, y = m.nonzero()
    index = np.full(m.shape, -1, int)
    index[m] = np.arange(len(x))
    h = np.maximum(0.5, 1.0 - z[sl][m].astype(float)) if depth else np.ones(len(x))
    assert np.isfinite(h).all()
    weight = h ** (5 / 3)
    east = y == m.shape[1] - 1
    west = y == 0
    north = x == 0
    # Exclude other small disconnected pieces of water on the north cut.
    gates = (east, west & (x * stride > 80), north, west & (x * stride <= 80))
    assert max(sum(np.int32(g) for g in gates)) == 1
    B = np.zeros((len(x), 4))
    for k, g in enumerate(gates):
        assert g.sum() >= 2, (stride, k, g.sum())
        B[g, k] = weight[g] / weight[g].sum()
    u = np.r_[index[1:, :].ravel(), index[:, 1:].ravel()]
    v = np.r_[index[:-1, :].ravel(), index[:, :-1].ravel()]
    good = (u >= 0) & (v >= 0)
    u, v = u[good], v[good]
    conductance = 2 / (1 / weight[u] + 1 / weight[v])
    rows = np.r_[u, v, u, v]
    cols = np.r_[u, v, v, u]
    L = coo_matrix(
        (np.tile(conductance, 4) * np.repeat([1, 1, -1, -1], len(u)), (rows, cols)),
        shape=(len(x), len(x)),
    ).tocsc()
    solve = splu(L[1:, 1:])
    # Four reference solutions with port 4 as a balancing sink.
    F = B - B[:, 3, None]
    H = np.zeros_like(B)
    H[1:] = solve.solve(F[1:])
    err = np.max(abs(L @ H - F))
    assert err < 1e-8, err
    meta = dict(
        nodes=len(x),
        resolution_m=10 * stride,
        edges=len(u),
        maximum_head_residual=err,
        boundary_m=[int(g.sum() * 10 * stride) for g in gates],
        depth_weight=depth,
    )
    print(meta, flush=True)
    return B, H, u, v, conductance, meta


def partition(domain, q):
    """Excess flow from first donor to first recipient over the mixed case."""
    B, H, u, v, w, _ = domain
    src = np.flatnonzero(q > 0)
    dst = np.flatnonzero(q < 0)
    assert len(src) == len(dst) == 2
    # Normalize only the local partition, never the model's water.
    flow = q.copy()
    drift = abs(flow.sum()) / q[src].sum()
    flow[dst] *= -flow[src].sum() / flow[dst].sum()
    flow /= flow[src].sum()
    phi = H @ flow
    f = w * (phi[u] - phi[v])
    a = np.where(f > 0, u, v)
    b = np.where(f > 0, v, u)
    order = np.argsort(-phi)
    rank = np.empty_like(order)
    rank[order] = np.arange(len(order))
    assert not np.any((rank[a] >= rank[b]) & (abs(f) > 0))
    # No recirculation in a scalar potential. Solve the passive donor
    # mass balance in topological order rather than iterating to a cutoff.
    enter = B @ np.maximum(flow, 0)
    total = np.bincount(b, abs(f), len(B)) + enter
    sink = -B @ np.minimum(flow, 0)
    residual = abs(total - np.bincount(a, abs(f), len(B)) - sink).sum()
    assert residual < 1e-6, residual
    tri = coo_matrix((-abs(f), (rank[b], rank[a])), shape=(len(B), len(B))).tocsr()
    tri.eliminate_zeros()
    tri.setdiag(np.where(total[order] > 0, total[order], 1.0))
    first = B[:, src[0]] * flow[src[0]]
    concentration = spsolve_triangular(tri, first[order], lower=True)[rank]
    c = concentration[sink > 0]
    mass = (sink * concentration).sum()
    mass_error = abs(mass - flow[src[0]])
    assert mass_error < 1e-6 and c.min() > -1e-6 and c.max() < 1 + 1e-6, (
        mass_error,
        c.min(),
        c.max(),
    )
    routed = concentration @ B[:, dst[0]]
    available = flow[src[0]]
    return float(routed - available), residual, mass_error, drift


def hydraulic(c):
    q, area, dt = faces(c)
    record = np.flatnonzero(((q > 1e-8).sum(1) == 2) & ((q < -1e-8).sum(1) == 2))
    np.savez_compressed(SCR / (c + "-fork.npz"), q=q, area=area, dt=dt, record=record)
    print(c, len(record), abs(q.sum(1)).max(), flush=True)


def screen(c, tag, domain):
    with np.load(SCR / (c + "-fork.npz")) as z:
        q, record = z["q"], z["record"]
    rows = np.array([partition(domain, q[t]) for t in record])
    np.savez_compressed(
        SCR / (c + "-" + tag + "-weights.npz"), rows=rows, record=record
    )
    d = dict(
        geometry=domain[-1],
        active=len(record),
        max_water=rows[:, 1].max(),
        max_label=rows[:, 2].max(),
        raw_relative=rows[:, 3].max(),
        range_fraction=np.percentile(rows[:, 0], [0, 10, 50, 90, 100]).tolist(),
    )
    save(c + "-" + tag + "-resolution.json", d)
    print(c, tag, d["max_water"], d["max_label"], d["range_fraction"], flush=True)


if __name__ == "__main__":
    tag = sys.argv[1]
    if tag == "extract":
        for c in os.environ["CASES"].split():
            hydraulic(c)
    else:
        res, terrain = {
            "mapped": (1, True),
            "uniform": (1, False),
            "coarse": (2, True),
        }[tag]
        domain = footprint(res, terrain)
        if sys.argv[2] == "test":
            for q in ([1, -1, 1, -1], [-1, 1, 1, -1], [2, -1, -3, 2]):
                print(q, partition(domain, np.asarray(q, float)))
        else:
            for c in sys.argv[2:]:
                screen(c, tag, domain)
