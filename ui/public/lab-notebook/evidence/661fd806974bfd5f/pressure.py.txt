"""Pressure scale at a tidal junction, using the unchanged hydraulic response."""

import numpy as np
from transient import DT, MODES, G, arms, geometry, operator

OPTIONS = (
    "zero",
    "suction",
    "stagnation",
    "approach",
    "recovery",
    "passing",
    "blocking",
    "wake",
    "delayed",
)
SHAPES = ("identity", "volume")
NAMES = tuple(shape + "_" + trial for shape in SHAPES for trial in OPTIONS)


def incoming(q, a):
    flux = np.maximum(q, 0)
    total = flux.sum(axis=1)
    power = (flux * (flux / a) ** 2).sum(axis=1)
    return np.divide(power, total, out=np.zeros_like(total), where=total > 0) / (2 * G)


def pressures(q, a, span):
    # Positive q points into the node. Last column is the approach at 140.
    assert np.all(a > 0) and np.all(np.isfinite(q))
    energy = incoming(q[:, :4], a[:, :4])
    other = incoming(q[:, 4:], a[:, 4:])
    cross = np.where(q[:, 0] * q[:, 3] < 0, np.minimum(abs(q[:, 0]), abs(q[:, 3])), 0.0)
    u = cross[:, None] / a[:, [0, 3]]
    side = (u**2).mean(axis=1) / (2 * G)
    # Advect one width. At slack the pressure source vanishes and the delayed
    # component also vanishes if the through path closes or changes direction.
    slow = np.zeros_like(side)
    for i in range(1, len(side)):
        if cross[i] > 0:
            weight = np.exp(-DT * u[i].mean() / span)
            last = slow[i - 1] if q[i, 0] * q[i - 1, 0] > 0 else 0.0
            slow[i] = weight * last + (1 - weight) * side[i]
    return np.column_stack(
        (
            np.zeros_like(energy),
            energy,
            -energy,
            other,
            other - energy,
            side,
            -side,
            slow,
            -slow,
        )
    )


def drive(g, h, ix, net):
    # Incoming downstream end of 25 and 27, upstream end of 26 and 30.
    ids = [g.channel_ids.index(j) for j in (25, 26, 27, 30, 173)]
    incoming_at = [1, 0, 1, 0, 1]
    q = []
    a = []
    for k, end, node in zip(ids, incoming_at, (26, 26, 26, 26, 140), strict=True):
        assert g.node_ids[(g.net.down if end else g.net.up)[k]] == node
        q.append((2 * end - 1) * h.flow[ix, k, end].astype(float))
        a.append(h.volume[ix, k].astype(float) / g.net.length[k])
    width = net["width"][ids].take([0, 3]).mean()
    return pressures(np.column_stack(q), np.column_stack(a), width)


def solution(net, q, stage, vol, path, pressure):
    m, r, _ = geometry(net, q, stage, vol, path)
    at = np.repeat([MODES.index(v) for v in SHAPES], len(OPTIONS))
    k, free, B, D, C, y, mem, solve, P, lift, Z = operator(
        net, path["west_fraction_30"]
    )
    source = P[:, 0]
    response = lift[:, 0]
    n = len(at)
    load = np.full((n, 2, 2), Z[0, 0])
    head = np.zeros((len(C), n))
    flows = np.zeros((B.shape[1], n))
    branches = 1 / np.sqrt(r[0, at, 1:])
    branches *= q[0] / branches.sum(axis=1, keepdims=True)
    changes = np.empty(((len(q) - 1) // 3, len(net["codes"]), n))
    levels = np.zeros((len(changes), len(free), n))
    rate = np.zeros_like(levels)
    balance = momentum = 0.0
    for i in range(1, len(q)):
        saved = mem[:, None] * flows
        passive = solve(C[:, None] * head - B @ saved)
        original = 0.5 * m[i, 0, 1] * (q[i] - q[i - 1]) + 0.25 * r[i, 0, 1] * q[
            i
        ] * abs(q[i])
        force = original + source @ passive + np.tile(pressure[i], len(SHAPES))
        branches, err = arms(branches, q[i], force[:, None], m[i, at], r[i, at], load)
        delta = branches.sum(axis=1) - q[i]
        new = passive - np.outer(response, delta)
        flows = saved + y[:, None] * (D @ new)
        residual = C[:, None] * (new - head) + B @ flows + np.outer(source, delta)
        balance = max(balance, float(abs(residual).max()))
        momentum = max(momentum, err)
        if i % 3 == 0:
            t = i // 3 - 1
            changes[t] = flows[:-1]
            changes[t, k] = delta
            levels[t, free] = new
            rate[t, free] = (new - head) / DT
        head = new
    assert balance < 1e-7 and momentum < 1e-8 and abs(changes[:, :, 0]).max() < 1e-7
    return changes, levels, rate, balance, momentum
