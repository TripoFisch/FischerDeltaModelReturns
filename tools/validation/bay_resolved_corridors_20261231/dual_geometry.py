"""Whole original pressure volumes, independent of the retained triangular cells."""

from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from audit import save
from corridor_flux import BAYS, setup
from corridor_inputs import NAMES, depth_groups, parser
from scipy import sparse
from scipy.sparse.csgraph import dijkstra
from support_grid import bary


def groups(env, clock):
    t = env.t
    f = env.data.fine
    n = len(t.degree)
    seeds = env.data.mesh.raw_nodes
    i = np.flatnonzero((~t.shared) | (t.node < t.node[t.next]))
    a, b = t.node[i], t.node[t.next[i]]
    length = np.linalg.norm(f.xy[a] - f.xy[b], axis=1)
    if clock == "wave":
        section = 0.5 * (f.bed[a] + f.bed[b])
        ensure(np.min(section) > 0, "nonpositive wet edge")
        length /= np.sqrt(9.81 * section)
    ensure(len(np.unique(seeds)) == len(seeds), "duplicated hydraulic seed")
    if clock == "original":
        return sparse.eye(n, format="csr"), {"seeds": n, "unassigned": 0}
    graph = sparse.csr_matrix((length, (a, b)), shape=(n, n))
    graph = graph + graph.T
    dist, pre, src = dijkstra(
        graph, directed=False, min_only=True, indices=seeds, return_predecessors=True
    )
    inside = np.isfinite(dist)
    ensure(np.array_equal(src[seeds], seeds), "lost seed")
    check = inside & (pre >= 0)
    parent = pre[check]
    ensure(
        check.sum() == inside.sum() - len(seeds)
        and np.all(src[check] == src[parent])
        and np.all(dist[check] > dist[parent]),
        "assignment crosses a dry gap",
    )
    code = np.full(n, -1)
    code[seeds] = np.arange(len(seeds))
    node = np.flatnonzero(inside)
    owner = code[src[node]]
    G = sparse.csr_matrix((np.ones(len(node)), (owner, node)), shape=(len(seeds), n))
    ensure(np.all(G.sum(axis=0).A1 == inside), "overlap between pressure volumes")
    return G, {
        "seeds": len(seeds),
        "unassigned": int((~inside).sum()),
        "farthest": float(np.max(dist[inside])),
        "max_size": int(max(np.diff(G.indptr))),
    }


def exact_area(env):
    # Exact linear surface on the median quadrilateral. The two triangles
    # each have half the sector area with weights from V, M and G.
    t = env.t
    weights = np.stack((t.sector * 11 / 18, t.sector * 7 / 36, t.sector * 7 / 36), axis=0)
    columns = np.stack((t.node, t.node[t.prev], t.node[t.next]))
    A = sparse.csr_matrix(
        (weights.ravel(), (np.tile(t.node, 3), columns.ravel())), shape=(len(t.degree),) * 2
    )
    ensure(np.max(abs(np.asarray(A.sum(axis=1)).ravel() - t.dual_area)) < 1e-6, "dual area")
    return A


def overlap(env):
    """Integrate each retained P1 test function on each original pressure volume."""
    t = env.t
    o = env.o
    index = shapely.STRtree(shapely.polygons(o.triangles))
    shape = (len(t.degree), len(o.area) * 3)
    W = sparse.csr_matrix(shape)
    for row in range(0, len(t.node), 10000):
        ids = np.arange(row, min(row + 10000, len(t.node)))
        corners = np.stack((t.points[ids], t.mid[ids], t.centre[ids], t.mid[t.prev[ids]]), axis=1)
        pieces = shapely.polygons(corners)
        local, coarse = index.query(pieces, predicate="intersects")
        part = shapely.intersection(pieces[local], index.geometries[coarse])
        area = shapely.area(part)
        wet = area > 1e-7
        coarse = coarse[wet]
        xy = shapely.get_coordinates(shapely.centroid(part[wet]))
        w = bary(xy, o.triangles[coarse])
        ensure(np.min(w) > -1e-5, "bad overlap barycentre")
        r = t.node[ids[local[wet]]]
        values = w * area[wet, None]
        col = 3 * coarse[:, None] + np.arange(3)
        W += sparse.csr_matrix((values.ravel(), (np.repeat(r, 3), col.ravel())), shape=shape)
    area = W.sum(axis=1).A1
    reverse = W.sum(axis=0).A1.reshape(-1, 3).sum(1)
    ensure(
        np.max(area - t.dual_area) < 1e-4 and np.max(abs(reverse - env.area)) < 1e-4, "overlap area"
    )
    return W


def allocate(env, G, W, A):
    t = env.t
    area = G @ t.dual_area
    depth = (G @ (A @ env.data.fine.bed)) / area
    integral = G @ W
    common = integral.sum(axis=1).A1
    complete = (abs(common - area) < 1e-5) & (abs(common - area) < 1e-8 * area)

    def assignment(names):
        columns = [env.masks[n] for n in names]
        columns.append(~np.any(columns, axis=0))
        region = integral @ np.repeat(np.stack(columns).T.astype(float), 3, axis=0)
        owner = region.argmax(1)
        return {k: (owner == idx) & (common > 0) for idx, k in enumerate(names)}

    masks = assignment(NAMES[:6])
    masks["transfer"] = np.any([masks[k] for k in NAMES[2:6]], axis=0)
    masks.update(assignment(BAYS))
    masks["bay_all"] = np.ones(len(area), bool)
    boundary = G @ (~t.cyclic).astype(float) > 0
    return SimpleNamespace(
        G=G,
        area=area,
        depth=depth,
        masks=masks,
        common=common,
        complete=complete,
        boundary=boundary,
    )


def inventory(env):
    W = overlap(env)
    A = exact_area(env)
    result = {}
    for key in ("original", "length", "wave"):
        G, info = groups(env, key)
        g = allocate(env, G, W, A)
        summary = {}
        for name, m in g.masks.items():
            summary[name] = {}
            for label, pick in depth_groups(g.depth).items():
                zone = m & pick
                summary[name][label] = {
                    "total": int(zone.sum()),
                    "complete": int((zone & g.complete).sum()),
                    "exterior": int((zone & g.boundary).sum()),
                    "area_km2": float(np.sum(g.area[zone]) / 1e6),
                    "comparable_km2": float(np.sum(g.area[zone & g.complete]) / 1e6),
                    "overlap_km2": float(np.sum(g.common[zone]) / 1e6),
                }
        result[key] = {"assignment": info, "regions": summary}
    return result


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, inventory(setup(a)))
