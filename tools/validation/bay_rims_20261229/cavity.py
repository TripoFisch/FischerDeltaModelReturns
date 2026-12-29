"""Simplify an interior vertex star while keeping all original shoreline edges."""

import numpy as np
import shapely
from matplotlib import tri as mtri
from scipy.spatial import Delaunay, QhullError, cKDTree

from history import mesh


def ccw(g, t):
    a, b, c = t.T
    value = (g.x[b] - g.x[a]) * (g.y[c] - g.y[a]) - (g.y[b] - g.y[a]) * (
        g.x[c] - g.x[a]
    )
    assert np.all(value != 0.0)
    neg = value < 0
    out = t.copy()
    out[neg] = out[neg][:, [0, 2, 1]]
    return out


def protect(g, tri, pick, sleeve):
    n = len(g.x)
    dry = np.any(g.depth[tri] <= 0.0, axis=1)
    marker = np.zeros(n, dtype=bool)
    marker[mesh.boundary_edges(tri)] = True
    marker[tri[dry]] = True
    if sleeve:
        marker[tri[np.any(marker[tri], axis=1)]] = True
    marker[pick] = True
    return marker


def selected(tri, candidates):
    # An independent set of vertices with disjoint triangle interiors.
    degree = np.bincount(tri.ravel(), minlength=len(candidates))
    n = len(degree)
    key = np.where(candidates, degree * n + np.arange(n), np.iinfo(np.int64).max)
    smallest = key.copy()
    local = np.min(key[tri], axis=1)
    for i in range(3):
        np.minimum.at(smallest, tri[:, i], local)
    use = candidates & (smallest == key)
    assert np.any(use) and (degree[use] >= 3).all()
    return use


def rings(tri, use, xy):
    hit = use[tri]
    assert np.max(hit.sum(axis=1)) <= 1
    row, col = np.nonzero(hit)
    centres = tri[row, col]
    # Distinct neighbours sorted by angle around the star's old centre.
    vertices = np.unique(
        np.column_stack(
            [
                np.repeat(centres, 2),
                tri[row[:, None], (col[:, None] + np.array([1, 2])) % 3].ravel(),
            ]
        ),
        axis=0,
    )
    c, v = vertices.T
    delta = xy[v] - xy[c]
    order = np.lexsort((np.arctan2(delta[:, 1], delta[:, 0]), c))
    c, v = vertices[order].T
    labels, counts = np.unique(c, return_counts=True)
    assert np.array_equal(labels, np.flatnonzero(use))
    assert np.array_equal(np.sort(centres), c)
    slots = np.repeat(np.arange(len(labels)), counts)
    offsets = np.r_[0, np.cumsum(counts)]
    next_vertex = np.roll(v, -1)
    next_vertex[offsets[1:] - 1] = v[offsets[:-1]]
    # Cross-check link edges with the original ring before choosing a diagonal.
    a = np.sort(tri[row[:, None], (col[:, None] + np.array([1, 2])) % 3], axis=1)
    b = np.sort(np.c_[v, next_vertex], axis=1)
    edge0 = np.column_stack([centres, a])
    edge1 = np.column_stack([c, b])
    assert np.array_equal(
        edge0[np.lexsort(edge0.T[::-1])], edge1[np.lexsort(edge1.T[::-1])]
    )
    return labels, v, slots, offsets


def retriangulate(xy, v, slots, bounds):
    n = len(bounds) - 1
    if hasattr(shapely, "constrained_delaunay_triangles") and shapely.geos_version >= (
        3,
        10,
        0,
    ):
        rings = shapely.linearrings(xy[v], indices=slots)
        polygons = shapely.polygons(rings)
        ok = shapely.is_valid(polygons)
        items = shapely.constrained_delaunay_triangles(polygons[ok])
        triangles, owner = shapely.get_parts(items, return_index=True)
        vertex = shapely.get_coordinates(triangles).reshape(-1, 4, 2)[:, :3]
        distance, indices = cKDTree(xy).query(vertex)
        assert np.max(distance) == 0.0
        return indices, np.flatnonzero(ok)[owner], "constrained Delaunay"
    # Only accept a fully supported cavity. Skip a concave case that an
    # unconstrained local Delaunay triangulation cannot tile exactly.
    pieces = []
    ids = []
    for k in range(n):
        l = v[bounds[k] : bounds[k + 1]]
        try:
            part = Delaunay(xy[l]).simplices
        except QhullError:
            continue
        if len(part) != len(l) - 2:
            continue
        pieces.append(l[part])
        ids.extend([k] * len(part))
    return np.concatenate(pieces), np.array(ids), "verified convex Delaunay"


def simplify(g, keep, pick, sleeve):
    t = ccw(g, g.tri[keep])
    xy = np.c_[g.x, g.y]
    used = np.zeros(len(xy), bool)
    used[t] = True
    protected = protect(g, t, pick, sleeve)
    todo = used & ~protected
    original_boundary = mesh.boundary_edges(t)
    skipped = []
    ledger = []
    while todo.any():
        use = selected(t, todo)
        labels, v, slots, bounds = rings(t, use, xy)
        created, tag, method = retriangulate(xy, v, slots, bounds)
        count = np.bincount(tag, minlength=len(labels))
        ok = count == np.diff(bounds) - 2
        valid = ok[tag]
        created = ccw(g, created[valid])
        cut = np.zeros_like(todo)
        cut[labels[ok]] = True
        trimmed = np.any(cut[t], axis=1)
        assert trimmed.sum() == len(created) + 2 * cut.sum()
        before = mesh.tri_area(g.x, g.y, t[trimmed]).sum()
        after = mesh.tri_area(g.x, g.y, created).sum()
        assert abs(before - after) < 1.0e-4
        t = np.vstack([t[~trimmed], created])
        skipped.extend(labels[~ok].tolist())
        todo[use] = False
        ledger.append(
            {
                "removed": int(cut.sum()),
                "protected_after_failure": int((~ok).sum()),
                "triangles": len(t),
                "area_change_m2": float(after - before),
            }
        )
    assert np.array_equal(mesh.boundary_edges(t), original_boundary)
    assert np.isin(np.flatnonzero(used & protected), t).all()
    return t, {
        "method": method,
        "steps": ledger,
        "skipped": skipped,
        "protected": int((used & protected).sum()),
    }


def make(g, keep, t):
    # No station or field interpolation uses an arbitrary remote triangle.
    # Restrict a fine sample's assignment to a corner of the enclosing cell.
    chosen = np.unique(t)
    local = np.searchsorted(chosen, t)
    xy = np.c_[g.x, g.y][chosen]
    locator = mtri.Triangulation(xy[:, 0], xy[:, 1], local).get_trifinder()

    def nearest(samples):
        enclosing = locator(samples[:, 0], samples[:, 1])
        assert np.all(enclosing >= 0)
        corners = local[enclosing]
        k = np.argmin(np.sum((xy[corners] - samples[:, None, :]) ** 2, axis=2), axis=1)
        return corners[np.arange(len(k)), k]

    centroids = np.c_[g.x[g.tri].mean(axis=1), g.y[g.tri].mean(axis=1)]
    element = np.full(len(g.tri), -1)
    element[keep] = nearest(centroids[keep])
    nodes = np.full(len(g.x), -1)
    nodes[chosen] = np.arange(len(chosen))
    removed = np.setdiff1d(np.unique(g.tri[keep]), chosen)
    if len(removed):
        nodes[removed] = nearest(np.c_[g.x[removed], g.y[removed]])
    empty = np.bincount(element[keep], minlength=len(chosen)) == 0
    neighbors = np.full(len(chosen), -1)
    # Empty vertices take their nearest incident fine triangle.
    fine = np.flatnonzero(keep)
    order = np.argsort(g.tri[fine].ravel(), kind="stable")
    start = np.cumsum(np.r_[0, np.bincount(g.tri[fine].ravel(), minlength=len(g.x))])
    for i in np.flatnonzero(empty):
        v = chosen[i]
        group = fine[order[start[v] : start[v + 1]] // 3]
        neighbors[i] = group[np.argmin(np.sum((centroids[group] - xy[i]) ** 2, axis=1))]
    out = mesh.Coarse(
        fine_node=chosen,
        lon=g.lon[chosen],
        lat=g.lat[chosen],
        x=xy[:, 0],
        y=xy[:, 1],
        tri=local,
        depth=g.depth[chosen].copy(),
        el_owner=element,
        node_owner=nodes,
        el_area=mesh.tri_area(g.x, g.y, g.tri),
        node_area=g.node_area,
        node_depth=g.depth[chosen],
        el_near=neighbors,
    )
    out.with_triangles(g)
    return out
