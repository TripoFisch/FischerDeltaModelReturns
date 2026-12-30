"""Storage response from independently assigned surfaces on both sides of a fork."""

import numpy as np
from footprints import CODES, curve
from transient import DT, MODES, arms, geometry, operator

OPTIONS = (
    "zero",
    "mapped300",
    "mapped600",
    "fixed300",
    "fixed600",
    "inner300",
    "inner600",
    "river300",
    "river600",
    "joint300",
    "joint600",
)
SHAPES = ("identity", "volume")
NAMES = tuple(shape + "_" + trial for shape in SHAPES for trial in OPTIONS)


def storage(g, h, z, ix, net, footprint):
    channels = [g.channel_ids.index(code) for code in CODES]
    base = (net["length"] * net["width"])[channels]
    areas = np.tile(base[:, None], (1, len(OPTIONS)))
    source = np.zeros((len(ix), len(CODES), len(OPTIONS)))
    ranges = {}
    for j, k in enumerate(channels):
        s = z[k][ix].astype(float).mean(axis=1)
        original = h.volume[ix, k].astype(float)
        local = {"stage": [float(s.min()), float(s.max())], "original": float(base[j])}
        for radius in ("300", "600"):
            surface, vol = curve(footprint, s, j, radius)
            ref = float(curve(footprint, np.array([s.mean()]), j, radius)[0][0])
            local[radius] = [float(surface.min()), ref, float(surface.max())]
            for l, tag in enumerate(OPTIONS):
                if not tag.endswith(radius):
                    continue
                method = tag[:-3]
                if (method == "inner" and j >= 3) or (method == "river" and j < 3):
                    continue
                area = footprint["mapped"][radius][j] if method == "mapped" else ref
                assert area > 0
                areas[j, l] = area
                # Only the volume change contributes. The initial inventory stays fixed.
                new = area * s if method in ("mapped", "fixed") else vol
                source[1:, j, l] = 0.5 * np.diff(new - original) / DT
                assert (
                    abs(
                        DT * 2 * source[:, j, l].sum()
                        - ((new[-1] - new[0]) - (original[-1] - original[0]))
                    )
                    < 1e-6
                )
        ranges[str(CODES[j])] = local
    return channels, np.tile(areas, (1, 2)), np.tile(source, (1, 1, 2)), ranges


def adjustments(C, solve, ends, areas, base):
    # Puts half of each reach's surface on each end. Only the local
    # nodes alter the system matrix, so invert the small update once.
    delta = ends @ ((areas - base[:, None]) / (2 * DT))
    assert np.all(C[:, None] + delta >= 0)
    ids = np.flatnonzero((delta != 0).any(axis=1))
    support = np.eye(len(C))[:, ids]
    inverse = solve(support)
    small = inverse[ids]
    d = delta[ids].T
    identity = np.eye(len(ids))
    gain = np.linalg.solve(identity + d[:, :, None] * small, d[:, :, None] * identity)

    def correction(head):
        return head - inverse @ np.einsum("nij,jn->in", gain, head[ids])

    return delta, correction


def solution(net, q, stage, vol, path, inputs):
    channels, areas, source_terms, _ = inputs
    m, r, _ = geometry(net, q, stage, vol, path)
    at = np.repeat([MODES.index(v) for v in SHAPES], len(OPTIONS))
    k, free, B, D, C, y, mem, solve, P, lift, _Z = operator(
        net, path["west_fraction_30"]
    )
    n = len(at)
    ends = np.zeros((len(free), len(channels)))
    for col, reach in enumerate(channels):
        ends[net["start"][reach], col] = 1
        ends[net["end"][reach], col] = 1
    ends = ends[free]
    base = (net["length"] * net["width"])[channels]
    delta_c, correct = adjustments(C, solve, ends, areas, base)
    cap = C[:, None] + delta_c
    source = P[:, 0]
    response = correct(np.tile(lift[:, 0, None], (1, n)))
    impedance = source @ response
    assert np.all(impedance > 0)
    load = np.repeat(impedance, 4).reshape(n, 2, 2)
    head = np.zeros((len(C), n))
    flows = np.zeros((B.shape[1], n))
    branches = 1 / np.sqrt(r[0, at, 1:])
    branches *= q[0] / branches.sum(axis=1, keepdims=True)
    changes = np.empty(((len(q) - 1) // 3, len(net["codes"]), n))
    levels = np.zeros((len(changes), len(free), n))
    rate = np.zeros_like(levels)
    balance = momentum = peak = 0.0
    for i in range(1, len(q)):
        saved = mem[:, None] * flows
        withdrawal = ends @ source_terms[i]
        passive = correct(solve(cap * head - B @ saved - withdrawal))
        original = 0.5 * m[i, 0, 1] * (q[i] - q[i - 1]) + 0.25 * r[i, 0, 1] * q[
            i
        ] * abs(q[i])
        force = original + source @ passive
        branches, err = arms(branches, q[i], force[:, None], m[i, at], r[i, at], load)
        delta = branches.sum(axis=1) - q[i]
        new = passive - response * delta
        flows = saved + y[:, None] * (D @ new)
        residual = cap * (new - head) + B @ flows + np.outer(source, delta) + withdrawal
        balance = max(balance, float(abs(residual).max()))
        momentum = max(momentum, err)
        peak = max(peak, float(abs(new).max()))
        if i % 3 == 0:
            t = i // 3 - 1
            changes[t] = flows[:-1]
            changes[t, k] = delta
            levels[t, free] = new
            rate[t, free] = (new - head) / DT
        head = new
    assert balance < 1e-7 and momentum < 1e-8 and abs(changes[:, :, 0]).max() < 1e-7
    return changes, levels, rate, balance, momentum, peak
