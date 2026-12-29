"""Opt-in research restart for a mixed pool. No region constants or solver hooks."""

import numpy as np


def estimate(faces, increments, openings, volumes, dt):
    """Propagate signed anomalies, replacing outgoing water at its old mean."""
    faces = np.asarray(faces, float)
    openings = np.asarray(openings, float)
    volumes = np.asarray(volumes, float)
    increments = np.asarray(increments, float)
    if (
        faces.ndim != 2
        or openings.shape != faces.shape
        or not faces.size
        or volumes.shape != (len(faces) + 1,)
        or increments.shape != faces.shape
        or not np.isfinite(dt)
        or dt <= 0
        or np.any(volumes <= 0)
        or np.any(faces < 0)
        or not all(np.isfinite(x).all() for x in (volumes, faces, increments, openings))
    ):
        raise ValueError("invalid pool restart history")
    if np.any((faces == 0) & (openings > 0)):
        raise ValueError("missing donor at an inflowing opening")
    mixed = np.divide(increments, faces, out=np.zeros_like(faces), where=faces > 0)
    take = np.maximum(-openings, 0).sum(axis=1) * dt / volumes[:-1]
    if np.any(take >= 1):
        raise ValueError("step would exhaust pool")
    entering = (np.maximum(openings, 0) * mixed).sum(axis=1) * dt
    mass = 0.0
    for fraction, arrive in zip(take, entering, strict=True):
        mass = mass * (1 - fraction) + arrive
    return float(mass)


def apply(grid, water, tr, issue, pool_name, offset, seconds=90000):
    """Book only the correction retained since the beginning of this interval.

    offset is a fixed anomaly in concentration at wet cells from a separate
    pre-issue analysis. Each flow row is the mean over the step ending there.
    Unadjusted channels and external water dilute the anomaly.
    """
    net = grid.net
    pool = grid.pool_names.index(pool_name)
    ports = np.flatnonzero(net.open_pool == pool)
    nodes = net.open_node[ports]
    if (
        not len(ports)
        or net.is_boundary[nodes].any()
        or any(np.isin(nodes, b.bank_node).any() for b in net.basins)
        or any((net.open_node == j).sum() != 1 for j in nodes)
    ):
        raise ValueError("unsupported pool connection")
    count, rem = divmod(seconds, grid.dt)
    begin = issue - int(count)
    if rem or count < 1 or begin < 0 or issue >= len(water.pool_volume):
        raise ValueError("incomplete prior tide")
    span = slice(begin + 1, issue + 1)
    v = water.pool_volume[begin : issue + 1, pool].astype(float)
    if v[-1] != tr.vp[pool] or np.any(
        water.qext[span][:, grid.qext_pool & (grid.qext_at == pool)]
    ):
        raise ValueError("inconsistent inventory or lateral exchange")
    q = water.opening_flow[span][:, ports].astype(float)
    donors = np.zeros_like(q)
    load = np.zeros_like(q)
    for k, j in enumerate(nodes):
        ends = np.flatnonzero(net.end_node == j)
        channel = ends % len(net.n)
        down = (ends >= len(net.n)).astype(int)
        flow = water.flow[span][:, channel, down].astype(float)
        into = np.maximum(0.0, flow * (2 * down - 1))
        ext = water.qext[span][:, ~grid.qext_pool & (grid.qext_at == j)]
        donors[:, k] = into.sum(axis=1) + np.maximum(0.0, ext).sum(axis=1)
        load[:, k] = into @ offset[net.end_cell[ends]]
    added = estimate(donors, load, q, v, grid.dt)
    c = tr.cp[pool] + added / v[-1]
    if not np.isfinite(c) or c < 0:
        raise ValueError("invalid initial pool concentration")
    tr.cp[pool] = c
    tr.added += added
    return added
