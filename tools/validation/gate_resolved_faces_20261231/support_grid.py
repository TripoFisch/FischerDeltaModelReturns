"""Resolved support of each retained coarse cell and edge on the original fine mesh."""

from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from scipy import sparse


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def bary(p, xy):
    a, b, q = xy[:, 1] - xy[:, 0], xy[:, 2] - xy[:, 0], p - xy[:, 0]
    scale = cross(a, b)
    u, v = cross(q, b) / scale, cross(a, q) / scale
    w = np.column_stack((1 - u - v, u, v))
    w[abs(w) < 1e-10] = 0.0
    return w


def normalize(w):
    ensure(np.min(w) > -1e-7, "outside triangle")
    w = w.clip(0, 1)
    return w / w.sum(1, keepdims=True)


def oriented(c):
    nodes = c.tri
    i = np.stack((nodes, np.roll(nodes, -1, axis=1)), axis=-1)
    xyz = c.xy[nodes]
    d = np.roll(xyz, -1, axis=1) - xyz
    signed = cross(d[:, 0], d[:, 1])
    # Use sorted endpoint order for a unique edge. Flip ownership to point outward.
    pairs = i.reshape(-1, 2)
    edges, _at, key = np.unique(
        np.sort(pairs, axis=1), axis=0, return_index=True, return_inverse=True
    )
    key = key.ravel()
    points = c.xy[edges]
    d = points[:, 1] - points[:, 0]
    L = np.linalg.norm(d, axis=1)
    norm = np.stack((d[:, 1], -d[:, 0]), axis=1) / L[:, None]
    sign = np.sign(signed).repeat(3) * np.where(pairs[:, 0] < pairs[:, 1], 1.0, -1.0)
    incidence = sparse.csr_matrix(
        (sign, (np.arange(len(pairs)) // 3, key)), shape=(len(nodes), len(edges))
    )
    degree = np.bincount(key)
    ensure(np.all((degree >= 1) & (degree <= 2)), "nonmanifold")
    inner = degree == 2
    ensure(np.all(np.asarray(incidence.sum(0))[0][inner] == 0), "bad orientation")
    side = np.asarray(incidence.T @ c.inside.astype(float))
    gate = inner & (side != 0)
    touch = abs(incidence) @ gate.astype(float) > 0
    ensure(np.sum(gate) > 0, "no gate")
    return SimpleNamespace(
        nodes=edges,
        L=L,
        n=norm,
        degree=degree,
        inside=gate,
        sign=side,
        points=points,
        B=incidence,
        gate=gate,
        touch=touch,
        area=abs(signed) / 2,
        triangles=xyz,
    )


def water_segments(o, fine, index):
    lines = shapely.linestrings(o.points)
    edge, cell = index.query(lines, predicate="intersects")
    first = bary(o.points[edge, 0], fine.xy[fine.tri[cell]])
    last = bary(o.points[edge, 1], fine.xy[fine.tri[cell]])
    change = last - first
    zero = np.divide(-first, change, out=np.zeros_like(first), where=change != 0)
    lo = np.max(np.where(change > 0, zero, 0.0), axis=1).clip(0, 1)
    hi = np.min(np.where(change < 0, zero, 1.0), axis=1).clip(0, 1)
    keep = (hi - lo > 1e-10) & ~np.any((change == 0) & (first < 0), axis=1)
    edge, cell, lo, hi, first, change = (x[keep] for x in (edge, cell, lo, hi, first, change))
    a = normalize(first + lo[:, None] * change)
    b = normalize(first + hi[:, None] * change)
    # Two triangles own the full same segment when a section follows a native edge.
    key = np.column_stack((edge, np.round(lo, 9), np.round(hi, 9)))
    _, start, owner, count = np.unique(
        key, axis=0, return_index=True, return_inverse=True, return_counts=True
    )
    ensure(np.all((count == 1) | (count == 2)), "ambiguous trace")
    order = np.lexsort((lo[start], edge[start]))
    uid = start[order]
    same = np.flatnonzero(edge[uid[1:]] == edge[uid[:-1]])
    ensure(np.max(hi[uid[same]] - lo[uid[same + 1]], initial=0.0) < 1e-8, "overlapping water")
    weight = (hi - lo) / count[owner.ravel()]
    total = np.bincount(edge, weight, minlength=len(lines))
    ensure(total.max() <= 1 + 1e-8, "area overcount")
    return SimpleNamespace(
        edge=edge,
        cell=cell,
        a=a,
        b=b,
        L=weight * o.L[edge],
        covered=abs(total - 1) < 1e-8,
        coverage=total,
        duplicate=int(np.sum(count > 1)),
        nodes=fine.tri[cell],
    )


def footprint(o, fine, index):
    coarse = shapely.polygons(o.triangles)
    parent, cell = index.query(coarse, predicate="intersects")
    pieces = shapely.intersection(coarse[parent], index.geometries[cell])
    area = shapely.area(pieces)
    keep = area > 1e-7
    points = shapely.get_coordinates(shapely.centroid(pieces[keep]))
    parent, cell, area = parent[keep], cell[keep], area[keep]
    # Sliver centroid arithmetic can lose precision. Discard only negligible
    # pieces; the area test below withholds any incompletely resolved cell.
    raw = bary(points, fine.xy[fine.tri[cell]])
    ok = np.min(raw, axis=1) > -1e-7
    w = normalize(raw[ok])
    parent, cell, area = parent[ok], cell[ok], area[ok]
    nodes = fine.tri[cell]
    operator = sparse.csr_matrix(
        ((w * area[:, None]).ravel(), (np.repeat(parent, 3), nodes.ravel())),
        shape=(len(coarse), len(fine.xy)),
    )
    size = np.asarray(operator.sum(axis=1)).ravel()
    coverage = size / o.area
    ensure(coverage.max() <= 1 + 1e-7, "volume overcount")
    return SimpleNamespace(
        matrix=operator,
        parent=parent,
        cell=cell,
        covered=abs(coverage - 1) < 1e-7,
        coverage=coverage,
    )


def build(c, fine):
    o = oriented(c)
    table = shapely.STRtree(shapely.polygons(fine.xy[fine.tri]))
    s = water_segments(o, fine, table)
    vol = footprint(o, fine, table)
    complete = vol.covered & ((abs(o.B) @ (~s.covered).astype(float)) == 0)
    return o, s, vol, complete
