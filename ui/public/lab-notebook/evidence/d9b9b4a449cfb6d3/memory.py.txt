"""Initialize stored tracer from a bounded, pre-issue history of branch offsets."""

import numpy as np

from partition import advance


def propagate(f, side, q, vin, volume):
    """Amounts of water and signed tracer go in. Keep the net effect on storage."""
    c = np.zeros(len(f))
    peak = 0.0
    total = 0.0
    for i, row in enumerate(q):

        def by_side(x):
            return np.bincount(side, x, minlength=len(f))

        arrive = by_side(row.clip(min=0))
        leave = by_side((-row).clip(min=0))
        load = by_side(vin[i])
        total += load.sum() - leave @ c
        if len(f) == 1:
            draw = leave[0] / volume[i]
            assert draw <= 1
            c = (c * (volume[i] - leave) + load) / volume[i + 1]
        else:
            c, _, _, draw = advance(c, f, volume[i], volume[i + 1], arrive, leave, load)
        peak = max(peak, draw)
    assert abs(c @ f * volume[-1] - total) < max(1.0, np.abs(vin).sum()) * 1e-10
    return c, total, peak


def route(w, g, idx, study, delta):
    """Represent a tide-mean error on each contributing channel end."""
    net = g.net
    ports = study.ports
    q = w.opening_flow[idx][:, ports].astype(float)
    ends = w.flow[idx].astype(float)
    rates = np.maximum(0, np.column_stack([-ends[:, :, 0], ends[:, :, 1]]))
    gain = np.zeros_like(q)
    lateral = ~g.qext_pool
    assert not net.is_boundary[study.nodes].any()
    pool_external = g.qext_pool & (g.qext_at == study.pool)
    assert not np.any(w.qext[idx][:, pool_external])
    for j, node in enumerate(study.nodes):
        assert all(node not in basin.bank_node for basin in net.basins)
        assert np.sum(net.open_node == node) == 1
        which = net.end_node == node
        incoming = rates[:, which]
        extra = w.qext[idx][:, lateral & (g.qext_at == node)].clip(min=0).sum(axis=1)
        total = incoming.sum(axis=1) + extra
        error = incoming @ delta[net.end_cell[which]]
        assert not np.any((total <= 0) & (q[:, j] > 0))
        gain[:, j] = np.divide(error, total, out=np.zeros_like(total), where=total > 0)
    amounts = q * g.dt
    return amounts, amounts.clip(min=0) * gain


def initialize(state, study, delta):
    w, _, g, issue, _, tr, clock, *_ = state
    p = study.pool
    first = issue - 25 * 3600 // g.dt
    assert first >= 0 and clock[issue] - clock[first] == 90000
    volume = w.pool_volume[first : issue + 1, p].astype(float)
    assert volume[-1] == tr.vp[p] and np.min(volume) > 0
    q, vin = route(w, g, slice(first + 1, issue + 1), study, delta)
    f = getattr(study, "f", np.ones(1))
    side = study.east if len(f) == 2 else np.zeros(len(study.ports), dtype=int)
    inc, mass, peak = propagate(f, side, q, vin, volume)
    initial = tr.mass()
    tide = tr.cp[p] + inc
    assert np.isfinite(tide).all() and tide.min() >= 0
    if len(f) == 2:
        study.c = tide
    tr.cp[p] = f @ tide
    study.prev = tr.cp[p] * tr.vp[p]
    study.start = tr.cp[p]
    tr.added += mass
    residual = abs(tr.mass() - initial - mass) / initial
    assert residual < 1e-9
    return {
        "increments": inc.tolist(),
        "added": float(mass),
        "residual": float(residual),
        "begin": int(clock[first]),
        "end": int(clock[issue]),
        "max_draw": float(peak),
    }
