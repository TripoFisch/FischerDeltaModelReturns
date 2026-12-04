"""Covariance on hydraulically isolated incidences, without changing transport."""
from __future__ import annotations

import numpy as np


def closed_connections(history, expected_records, threshold):
    """A missing interval or nonfinite value cannot establish a closed edge."""
    history = np.asarray(history)
    if history.ndim < 2 or expected_records <= 0 or threshold < 0:
        raise ValueError("flow history needs positive expected coverage and a nonnegative threshold")
    complete = np.isfinite(history).all(axis=0) & (len(history) == expected_records)
    maximum = np.max(np.where(np.isfinite(history), np.abs(history), -np.inf), axis=0, initial=-np.inf)
    return complete & (maximum <= threshold), complete, maximum


def history_masks(water, issue, window, threshold):
    selected = slice(max(0, issue - window + 1), issue + 1)
    result, masks = {}, {}
    for name, values in (("channel_ends", water.flow), ("pool_openings", water.opening_flow)):
        history = values[selected]
        closed, complete, maximum = closed_connections(history, window, threshold)
        masks[name] = closed
        result[name] = {"records": len(history), "expected_records": window,
                        "closed": np.argwhere(closed).tolist(), "unknown": np.argwhere(~complete).tolist(),
                        "maximum_abs_flow_m3s": np.where(np.isfinite(maximum), maximum, None).tolist()}
    result["record_interval_inclusive"] = [max(0, issue - window + 1), issue]
    return masks, result


def guarded_ends(net, closed, points):
    """Keep the existing observation operator's shared-node interpolation valid."""
    retained = np.array(closed, dtype=bool, copy=True)
    guarded = []
    for name, c, x in points:
        half = float(net.length[c] / net.n[c]) / 2
        for side, within in ((0, x < half), (1, net.length[c] - x < half)):
            if retained[c, side] and within:
                retained[c, side] = False
                guarded.append({"gauge": name, "channel_index": int(c), "side": side})
    return retained, guarded


def distances(net, points, closed_ends, closed_openings):
    """Split end incidences before shortest paths; never cut a whole channel."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    from fdmr_plugins.transport.assimilate import _at
    nn, nc, npool = net.nodes, len(net.n), net.pools
    closed_ends, closed_openings = np.asarray(closed_ends), np.asarray(closed_openings)
    if closed_ends.shape != (nc, 2) or closed_openings.shape != (len(net.openings),):
        raise ValueError("closure masks must match individual channel ends and pool openings")
    ends = np.arange(nn, nn + 2 * nc).reshape(nc, 2)
    pools = np.arange(nn + 2 * nc, nn + 2 * nc + npool)
    parent = list(range(nn + 2 * nc + npool))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for c in range(nc):
        for side, node in enumerate((net.up[c], net.down[c])):
            if not closed_ends[c, side]:
                parent[find(int(ends[c, side]))] = find(int(node))
    roots = sorted({find(i) for i in range(len(parent))})
    index = {r: k for k, r in enumerate(roots)}
    vertex = np.array([index[find(i)] for i in range(len(parent))])
    up, down = vertex[ends[:, 0]], vertex[ends[:, 1]]
    edges = {}
    def edge(a, b, weight):
        if a != b:
            key = (min(a, b), max(a, b))
            edges[key] = min(edges.get(key, np.inf), weight)
    for c in range(nc):
        edge(up[c], down[c], float(net.length[c]))
    for k, (p, node) in enumerate(net.openings):
        if not closed_openings[k]:
            edge(vertex[pools[p]], vertex[node], 1e-6)
    size = len(roots)
    if edges:
        ij = np.asarray(list(edges))
        graph = csr_matrix((list(edges.values()), (ij[:, 0], ij[:, 1])), shape=(size, size))
    else:
        graph = csr_matrix((size, size))
    source_ends = sorted({int(up[c]) for _, c, _ in points} | {int(down[c]) for _, c, _ in points})
    shortest = dijkstra(graph, directed=False, indices=source_ends)
    row = {e: k for k, e in enumerate(source_ends)}
    centre = (np.arange(net.cells) - net.first[net.channel_of] + .5) * net.dx
    lengths = net.length[net.channel_of]
    cells, nodes, pool_dist = [], [], []
    for _, c, x in points:
        to = np.minimum(x + shortest[row[up[c]]], net.length[c] - x + shortest[row[down[c]]])
        dc = np.minimum(to[up[net.channel_of]] + centre, to[down[net.channel_of]] + lengths - centre)
        same = net.channel_of == c
        dc[same] = np.minimum(dc[same], np.abs(centre[same] - x))
        cells.append(dc)
        nodes.append(to[vertex[:nn]])
        pool_dist.append(to[vertex[pools]])
    cells, nodes, pool_dist = np.array(cells), np.array(nodes), np.array(pool_dist).reshape(len(points), npool)
    point_dist = np.zeros((len(points), len(points)))
    for i, (_, c, x) in enumerate(points):
        for j in range(len(points)):
            if i != j:
                point_dist[i, j] = _at(cells[j], nodes[j], net, c, x)
    return {"cells": cells, "nodes": nodes, "pools": pool_dist, "points": np.minimum(point_dist, point_dist.T)}


def gain(net, points, closed_ends, closed_openings, length, ratio, cutoff=3.):
    from fdmr_plugins.transport.assimilate import Gain
    original = Gain(net, points, length, ratio, cutoff)
    closed_ends, guards = guarded_ends(net, closed_ends, points)
    if not np.any(closed_ends) and not np.any(closed_openings):
        return original, {"observer_guards": guards, "maximum_covariance_change": 0., "graph_changed": False}
    distance = distances(net, points, closed_ends, closed_openings)
    candidate = Gain.__new__(Gain)
    candidate.names, candidate.length, candidate.ratio = original.names, original.length, original.ratio
    candidate.distance = distance
    maximum = 0.
    for key, value in distance.items():
        corr = np.where(value <= cutoff * length, np.exp(-value / length), 0.)
        setattr(candidate, key, corr)
        maximum = max(maximum, float(np.max(np.abs(corr - getattr(original, key)), initial=0)))
    return candidate, {"observer_guards": guards, "maximum_covariance_change": maximum,
                       "graph_changed": maximum > 0,
                       "effective_closed_channel_ends": np.argwhere(closed_ends).tolist(),
                       "effective_closed_pool_openings": np.flatnonzero(closed_openings).tolist()}
