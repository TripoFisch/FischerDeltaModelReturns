"""Conservative issue-time extension into the previous tide's incoming volume."""
from collections import defaultdict
import numpy as np


def largest_pulse(q, dt):
    """Volume entering the node on a single uninterrupted run. Require reversal."""
    q = np.asarray(q, dtype=float)
    if q.ndim != 1 or not np.all(np.isfinite(q)) or not (0 < dt < np.inf):
        raise ValueError("invalid historical channel flow")
    if not np.any(q < 0) or not np.any(q > 0):
        return 0.
    best = partial = 0.
    for x in q:
        partial = partial + dt * x if x > 0 else 0.
        best = max(best, partial)
    return float(best)


def taper(v, sweep):
    """Cell means of the triangular footprint, integrated in volume coordinates."""
    if not sweep:
        return np.zeros_like(v, dtype=float)
    if not np.isfinite(sweep) or sweep < 0 or not np.all(np.isfinite(v)) or min(v) <= 0:
        raise ValueError("invalid reach volume")
    x = np.cumsum(v, dtype=float)
    edge = np.minimum(x, sweep)
    primitive = edge * (1 - .5 * edge / sweep)
    return np.diff(primitive, prepend=0.) / v


def extend(grid, tr, flows, original, channels, reserved):
    """Only the named parent footprint can supply an increment. No relaying."""
    net = tr.net
    n = len(net.n)
    assert flows.shape == (90000 // grid.dt, n, 2)
    assert len(set(channels)) == len(channels) and set(channels) <= set(reserved)
    values = defaultdict(list)
    for number in channels:
        j = grid.channel_ids.index(number)
        for port in (j, j+n):
            x = net.end_cell[port]
            values[net.end_node[port]].append(float(tr.c[x]-original[x]))
    records = []
    changes = np.zeros_like(tr.c)
    for j, number in enumerate(grid.channel_ids):
        if number in reserved:
            continue
        groups = [values.get(net.end_node[port]) for port in (j, j+n)]
        if not any(groups):
            continue
        sl = slice(net.first[j], net.last[j]+1)
        water = tr.v[sl]
        if not np.all(water > 0):
            continue
        limit = water.sum() / (2 if all(groups) else 1)
        for k, incident in enumerate(groups):
            if not incident:
                continue
            into = flows[:, j, k] * (1 if k else -1)
            pulse = largest_pulse(into, grid.dt)
            reach = min(pulse, limit)
            side = slice(None, None, -1 if k else 1)
            weights = taper(water[side], reach)[side]
            jump = np.mean(incident)
            inc = np.clip(jump * weights, -2*original[sl]/3, 2*original[sl])
            changes[sl] += inc
            records.append(dict(channel=int(number), port=k, pulse=pulse, volume=float(reach),
                                incident=float(jump), added=float(inc @ water)))
    before = tr.mass()
    assert np.all(tr.c+changes >= 0)
    tr.c += changes
    amount = float(changes @ tr.v)
    assert abs(tr.mass()-before-amount) < 1e-10 * before
    assert abs(sum(e['added'] for e in records)-amount) < 1e-10 * before
    tr.added += amount
    return dict(endpoints=records, added=amount)

