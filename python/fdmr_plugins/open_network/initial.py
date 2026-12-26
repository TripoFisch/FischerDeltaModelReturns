"""Optional steady start for an ungated, river-fed open network component."""

import math

import numpy as np

from fdmr_plugins.tidal_network import points_from


def equilibrate(net, run, gates, members, first_flow):
    """Set only this component's initial state. Leave forcing and clocks alone.

    Use the same sections, resistance, numerics and junction equations as the
    time-dependent solve. Hold inflow at t0 and the sea at the existing start
    level. Single-opening side pools have zero exchange in steady flow, so
    solve without their storage and initialize each at its junction level.
    """
    import fdmr_py

    local = {node: i for i, node in enumerate(members)}
    if any(g.from_node in local or g.to_node in local for g in gates):
        raise ValueError("a steady start requires an ungated component")
    indices, channels = [], []
    for i, (up, down, *geometry) in enumerate(net.channels):
        if up in local:
            indices.append(i)
            channels.append((local[up], local[down], *geometry))
    levels, points, elements = run.initial
    start = ([levels[j] for j in members], [points[i] for i in indices], [])
    day = math.ceil(86_400 / run.dt)
    limit = 60 * day
    stage = [(local[j], [levels[j]] * limit) for j, _ in run.stage if j in local]
    inflow = [(local[j], [q] * limit) for j, q in first_flow.items() if j in local]
    if not channels or not stage or not inflow:
        raise ValueError("a steady start needs channels, a stage and an inflow")
    sv = fdmr_py.SaintVenant(
        len(local),
        channels,
        [],
        [],
        [],
        start,
        run.dt,
        limit,
        run.theta,
        1e-4,
        stage,
        inflow,
        [],
        [],
        [],
    )
    # Check the interior as well as the ends. A backwater can still be
    # filling even when the sea level and upstream discharge are constant.
    previous = points_from(np.array([sv.points()]), channels)
    for elapsed in range(1, limit // day + 1):
        for _ in range(day):
            sv.step([], [])
        now = points_from(np.array([sv.points()]), channels)
        dz = np.max(np.abs(np.hstack(now.z) - np.hstack(previous.z)))
        dq = np.max(np.abs(np.hstack(now.q) - np.hstack(previous.q)))
        spread = np.max([np.ptp(q) for q in now.q])
        if dz < 0.001 and dq < 0.1 and spread < 0.1:
            break
        previous = now
    else:
        raise ValueError("steady start did not converge within 60 days")

    for j, z in zip(members, sv.node_levels(), strict=True):
        levels[j] = z
    for i, z, q in zip(indices, now.z, now.q, strict=True):
        points[i] = (z[0].tolist(), q[0].tolist())
    for i, (_, openings, _) in enumerate(net.pools):
        [(node, *_)] = openings
        if node in local:
            elements[i] = [levels[node], 0.0]
    return elapsed
