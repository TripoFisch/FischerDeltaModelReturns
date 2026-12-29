"""Infer initial conductivity from the connected channel graph, before warmup."""

import itertools

import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve


def tidal_mean(times, values, cutoff):
    """Equal weight per sampled hour. Ignore the future, gaps and stale records."""
    use = (
        (times <= cutoff)
        & (times > cutoff - 90000)
        & (values > 0)
        & np.isfinite(values)
    )
    bins = (cutoff - times[use]) // 3600
    hours = np.unique(bins)
    if len(hours) < 18 or min(hours) >= 4 or max(hours) < 20:
        return None
    return float(np.mean([values[use][bins == h].mean() for h in hours]))


def interpolate(net, tr, points):
    """Minimize the wet graph's weighted squared gradients. No advection here.

    Each degree of freedom is a junction or an internal section at a measured
    position. A pool just shares the mean of its incident junctions for this
    initial estimate. An isolated component inherits the network median.
    """
    if len(points) < 3:
        raise ValueError("insufficient initial data")
    entries = {}
    for channel, x, c in points:
        if not (0 <= x <= net.length[channel] and np.isfinite(c) and c > 0):
            raise ValueError("invalid anchor")
        entries.setdefault(channel, {}).setdefault(float(x), []).append(c)
    volumes = np.bincount(net.channel_of, tr.v, minlength=len(net.n))
    area = volumes / net.length
    count = net.nodes
    edges = []
    anchors = {}
    coords = []
    for k, (left, right, L) in enumerate(
        zip(net.up, net.down, net.length, strict=True)
    ):
        ids = {0.0: left, float(L): right}
        for x, values in entries.get(k, {}).items():
            if x not in ids:
                ids[x] = count
                count += 1
            anchors.setdefault(ids[x], []).extend(values)
        xs = sorted(ids)
        coords.append((xs, [ids[x] for x in xs]))
        for a, b in itertools.pairwise(xs):
            if area[k] > 0:
                edges.append((ids[a], ids[b], area[k] / (b - a)))
    i, j, w = zip(*edges, strict=True)
    mat = coo_matrix((w, (i, j)), shape=(count, count)).tocsr()
    mat = mat + mat.T
    lap = diags(np.asarray(mat.sum(axis=1)).ravel()) - mat
    fixed = np.array(sorted(anchors), dtype=int)
    default = float(np.median([c for k, x, c in points]))
    result = np.full(count, default)
    result[fixed] = [np.mean(anchors[v]) for v in fixed]
    _, label = connected_components(mat, directed=False)
    isolated = ~np.isin(label, label[fixed])
    free = ~isolated
    free[fixed] = False
    if free.any():
        result[free] = spsolve(lap[free][:, free], -lap[free][:, fixed] @ result[fixed])
    if (
        not np.isfinite(result).all()
        or result.min() < result[fixed].min() - 1e-5
        or result.max() > result[fixed].max() + 1e-5
    ):
        raise ValueError("unbounded graph estimate")
    cells = np.empty_like(tr.c)
    for k, (xs, index) in enumerate(coords):
        centers = (np.arange(net.n[k]) + 0.5) * net.length[k] / net.n[k]
        cells[net.first[k] : net.last[k] + 1] = np.interp(centers, xs, result[index])
    pools = np.full(net.pools, default)
    for p in range(net.pools):
        adjacent = net.open_node[net.open_pool == p]
        if len(adjacent):
            pools[p] = result[adjacent].mean()
    return cells, result[: net.nodes], pools, int(isolated.sum())


def install(tr, points, kind):
    if kind == "graph":
        tr.c[:], tr.cn[:], tr.cp[:], isolated = interpolate(tr.net, tr, points)
        return isolated
    if kind == "flat":
        c = np.median([v for j, x, v in points])
        for vector in (tr.c, tr.cn, tr.cp):
            vector.fill(c)
        return 0
    raise ValueError(kind)
