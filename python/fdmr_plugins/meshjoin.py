"""Where one mesh reach meets another (issue #113; specification 7.4): an
inner mesh, such as a bay's, handing over to an outer one, such as a coastal
model's, inside the inner mesh's own open boundary, where a model is weakest.

The join is a line, and both meshes end on it with the same nodes, so that
nothing is tracked by both and no water by neither (the first of the four
join promises):

- `cut_inside`: the inner mesh is cut `inside_m` inside its open boundary:
  its triangles whose centre lies nearer than that to the open-sea edges go,
  and with them any piece left cut off. The boundary edges this makes are
  the join (`join_edges`), and the inner mesh's own open boundary is gone:
  what crosses the line passes to the outer mesh.
- `stitch`: the outer mesh is triangulated over its own nodes and the join's
  nodes together (Delaunay's triangulation), less its nodes inside the inner
  mesh or within `margin_m` of the join, and less every triangle that reaches
  into the inner mesh (`overlaps`). Each of the join's edges must be an edge of
  the result; an outer node in the way of one (within the circle on it as
  diameter, where Delaunay's triangulation would not keep it) is dropped and
  the triangulation made again. So the outer mesh's edge along the join is
  the inner's, node for node.

Both meshes give x, y in one plane: the outer's are the inner's own
coordinates, by `plane_fit` (a cubic in longitude and latitude fitted to the
inner mesh's nodes, exact at its join nodes), so a parcel crossing at a
point of the line enters the other mesh at the same point.

The other promises are kept by the runner each hour: the outer mesh's flow
across each part of the line is made the inner's (fdmr_plugins.fvcom.correct,
`match_crossings`, the inner's flow being held by its own other joins), the
outer's water quality meets the inner's along the line (`seam`), and the
compute engine passes parcels and flow particles across one for one.
"""

from __future__ import annotations

import numpy as np


class JoinCoverageError(ValueError):
    """Requested donor edges without a valid connected receiving wet cell."""

    def __init__(self, edges, reason: str):
        self.edges = [tuple(int(v) for v in edge) for edge in edges]
        self.reason = reason
        super().__init__(f"{len(self.edges)} join edges fail final coverage: {reason}")


def edge_owners(tri: np.ndarray) -> dict[tuple[int, int], list[int]]:
    """Each undirected edge's triangle indices."""
    owners: dict[tuple[int, int], list[int]] = {}
    for i, row in enumerate(tri):
        for a, b in zip(row, np.roll(row, -1)):
            owners.setdefault(tuple(sorted((int(a), int(b)))), []).append(i)
    return owners


def validate_join(ix, iy, itri, join, ox, oy, otri, probe_m: float = 1.0) -> dict:
    """Check the final meshes, not the intermediate triangulation.

    Every requested donor edge must have one receiver triangle on its other
    side in a single connected component. Interior probes use at most one
    metre, reduced for small cells; no nearest-node or nearest-cell snapping.
    Returned offending edges retain the donor's node indices.
    """
    from .fvcom.mesh import Locator

    ix, iy, ox, oy = (np.asarray(a, float) for a in (ix, iy, ox, oy))
    itri, otri, join = (np.asarray(a, int).reshape(-1, width) for a, width in ((itri, 3), (otri, 3), (join, 2)))
    if not len(join):
        raise JoinCoverageError([], "no shared boundary was declared")
    if not len(otri) or not largest_piece(otri).all():
        raise JoinCoverageError(join, "recipient water is empty or disconnected")
    if not np.isfinite(probe_m) or probe_m <= 0:
        raise ValueError("join probe distance must be finite and positive")
    inner, outer = edge_owners(itri), edge_owners(otri)
    coordinates = {}
    for i, xy in enumerate(zip(ox, oy)):
        coordinates.setdefault(xy, []).append(i)
    missing, matched = [], []
    for a, b in join:
        aa, bb = coordinates.get((ix[a], iy[a]), []), coordinates.get((ix[b], iy[b]), [])
        owner = inner.get(tuple(sorted((int(a), int(b)))), [])
        if len(aa) != 1 or len(bb) != 1 or len(owner) != 1:
            missing.append((a, b))
            continue
        receiver = outer.get(tuple(sorted((aa[0], bb[0]))), [])
        if len(receiver) != 1:
            missing.append((a, b))
            continue
        matched.append((int(a), int(b), owner[0], receiver[0]))
    if missing:
        raise JoinCoverageError(missing, "edge is not a boundary of both final meshes")
    donor_points, receiver_points, distances, bad = [], [], [], []
    for a, b, donor, receiver in matched:
        middle = np.array([(ix[a]+ix[b])/2, (iy[a]+iy[b])/2])
        tangent = np.array([ix[b]-ix[a], iy[b]-iy[a]])
        length = float(np.linalg.norm(tangent))
        if length <= 0:
            bad.append((a, b))
            continue
        normal = np.array([-tangent[1], tangent[0]])/length
        own_centre = np.array([ix[itri[donor]].mean(), iy[itri[donor]].mean()])
        other_centre = np.array([ox[otri[receiver]].mean(), oy[otri[receiver]].mean()])
        signed = float(np.dot(normal, own_centre-middle))
        if signed < 0:
            normal = -normal
        own_distance = abs(signed)
        other_distance = -float(np.dot(normal, other_centre-middle))
        epsilon = min(float(probe_m), length*.01, own_distance*.1, other_distance*.1)
        if epsilon <= 1e-7:
            bad.append((a, b))
            continue
        donor_points.append(middle+epsilon*normal)
        receiver_points.append(middle-epsilon*normal)
        distances.append(epsilon)
    if bad:
        raise JoinCoverageError(bad, "degenerate cells or receiver on the donor side")
    donor_points, receiver_points = np.asarray(donor_points), np.asarray(receiver_points)
    donor_locator, receiver_locator = Locator(ix, iy, itri), Locator(ox, oy, otri)
    locate = lambda locator, points: locator.find(points[:, 0], points[:, 1]) >= 0  # noqa: E731
    good = (locate(donor_locator, donor_points) & locate(receiver_locator, receiver_points)
            & ~locate(receiver_locator, donor_points) & ~locate(donor_locator, receiver_points))
    if not good.all():
        raise JoinCoverageError(join[~good], "side probes reveal a gap or overlapping ownership")
    return {"requested_edges": len(join), "shared_edges": len(join), "connected_receiver": True,
            "minimum_probe_m": float(min(distances)), "maximum_probe_m": float(max(distances)), "relocation_m": 0.0}


def grow_ownership(tri: np.ndarray, keep: np.ndarray, validate, max_rounds: int = 64):
    """Restore only original donor triangles adjoining unsupported seam edges.

    ``validate(keep)`` returns a successful receipt or raises JoinCoverageError
    with edges in the original donor numbering. Ownership only grows. A failed
    attempt leaves the caller's mask untouched and never returns a partial cut.
    """
    keep = np.asarray(keep, bool).copy()
    owners = edge_owners(tri)
    history = []
    for iteration in range(max_rounds+1):
        try:
            receipt = validate(keep)
            return keep, receipt, history
        except JoinCoverageError as error:
            add = sorted({i for edge in error.edges for i in owners.get(tuple(sorted(edge)), []) if not keep[i]})
            if not add or iteration == max_rounds:
                raise ValueError(f"no valid coastal seam after {iteration} source-triangle restoration rounds: {error}") from error
            history.append({"missing_edges": [list(e) for e in error.edges], "restored_triangles": add,
                            "reason": error.reason})
            keep[add] = True


def segment_distance(px: np.ndarray, py: np.ndarray, ax, ay, bx, by) -> np.ndarray:
    """Distance from each point (n,) to the nearest of the segments (m,): (n,)."""
    px, py = np.asarray(px, float)[:, None], np.asarray(py, float)[:, None]
    ax, ay, bx, by = (np.asarray(v, float)[None, :] for v in (ax, ay, bx, by))
    dx, dy = bx - ax, by - ay
    L2 = np.maximum(dx * dx + dy * dy, 1e-12)
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0.0, 1.0)
    return np.hypot(px - (ax + t * dx), py - (ay + t * dy)).min(axis=1)


def edges_of(t: np.ndarray) -> np.ndarray:
    return np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)


def boundary_edges(t: np.ndarray) -> np.ndarray:
    e, n = np.unique(edges_of(t), axis=0, return_counts=True)
    return e[n == 1]


def largest_piece(tri: np.ndarray) -> np.ndarray:
    """Which triangles are in the largest edge-connected piece: a mask."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    if not len(tri):
        return np.zeros(0, bool)
    e = edges_of(tri)
    owner = np.tile(np.arange(len(tri)), 3)
    key = e[:, 0] * (int(e.max()) + 1) + e[:, 1]
    o = np.argsort(key, kind="stable")
    same = key[o][1:] == key[o][:-1]
    a = coo_matrix((np.ones(same.sum()), (owner[o][:-1][same], owner[o][1:][same])), shape=(len(tri), len(tri)))
    _, label = connected_components(a, directed=False)
    return label == np.bincount(label).argmax()


def cut_inside(x: np.ndarray, y: np.ndarray, tri: np.ndarray, open_edges, inside_m: float) -> np.ndarray:
    """Which triangles the inner mesh keeps: those whose centre lies at least
    `inside_m` from its open-sea edges, in the largest piece left (a mask)."""
    oe = np.asarray(open_edges, dtype=int).reshape(-1, 2)
    if not len(oe):
        raise ValueError("the mesh has no open-sea edges to cut inside")
    cx, cy = x[tri].mean(axis=1), y[tri].mean(axis=1)
    d = segment_distance(cx, cy, x[oe[:, 0]], y[oe[:, 0]], x[oe[:, 1]], y[oe[:, 1]])
    keep = d >= inside_m
    out = np.zeros(len(tri), bool)
    idx = np.flatnonzero(keep)
    out[idx[largest_piece(tri[keep])]] = True
    return out


def join_edges(tri: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """The edges the cut makes: boundary edges of the kept triangles that were
    between two triangles before (node pairs, in the full mesh's numbering)."""
    inner = {tuple(e) for e in boundary_edges(tri[keep]).tolist()}
    before = {tuple(e) for e in boundary_edges(tri).tolist()}
    return np.array(sorted(inner - before), dtype=int).reshape(-1, 2)


def subset(n: int, tri: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The nodes the triangles use, in order, and the triangles renumbered to
    them: (old index of each new node, new triangles)."""
    used = np.unique(tri)
    remap = np.full(n, -1)
    remap[used] = np.arange(len(used))
    return used, remap[tri]


def plane_fit(lon: np.ndarray, lat: np.ndarray, x: np.ndarray, y: np.ndarray):
    """A map from longitude, latitude to a mesh's own x, y: a cubic in both,
    by least squares on its nodes (any map projection is smooth enough over a
    few degrees for that). Returns the map and its largest miss on the nodes, m."""
    lon0, lat0 = float(np.mean(lon)), float(np.mean(lat))

    def cols(lo, la):
        a, b = np.asarray(lo, float) - lon0, np.asarray(la, float) - lat0
        return np.column_stack([a ** i * b ** j for i in range(4) for j in range(4 - i)])

    A = cols(lon, lat)
    cx, *_ = np.linalg.lstsq(A, x, rcond=None)
    cy, *_ = np.linalg.lstsq(A, y, rcond=None)
    miss = float(np.hypot(A @ cx - x, A @ cy - y).max())
    return (lambda lo, la: (cols(lo, la) @ cx, cols(lo, la) @ cy)), miss


def inside(x: np.ndarray, y: np.ndarray, tri: np.ndarray, px: np.ndarray, py: np.ndarray) -> np.ndarray:
    """Whether each point lies in one of the triangles (on an edge counts)."""
    from .fvcom.mesh import Locator

    if not len(px):
        return np.zeros(0, bool)
    return Locator(x, y, tri).find(np.asarray(px, float), np.asarray(py, float)) >= 0


def overlaps(px: np.ndarray, py: np.ndarray, tri: np.ndarray, ix: np.ndarray, iy: np.ndarray, itri: np.ndarray) -> np.ndarray:
    """Which triangles reach into the inner mesh's water: any of seven points
    of each (its centre, and toward each corner and each edge's middle, a
    tenth of the way back from them) lies inside the inner mesh. A triangle
    that only touches it along an edge or at a corner does not."""
    cx, cy = px[tri].mean(axis=1), py[tri].mean(axis=1)
    pts = [(cx, cy)]
    for i in range(3):
        a, b = tri[:, i], tri[:, (i + 1) % 3]
        pts.append((cx + 0.9 * (px[a] - cx), cy + 0.9 * (py[a] - cy)))
        pts.append((cx + 0.9 * ((px[a] + px[b]) / 2 - cx), cy + 0.9 * ((py[a] + py[b]) / 2 - cy)))
    out = np.zeros(len(tri), bool)
    for x_, y_ in pts:
        out |= inside(ix, iy, itri, x_, y_)
    return out


def stitch(ox: np.ndarray, oy: np.ndarray, jx: np.ndarray, jy: np.ndarray, jedges: np.ndarray,
           ix: np.ndarray, iy: np.ndarray, itri: np.ndarray, margin_m: float, rounds: int = 20) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The outer mesh over its candidate nodes (ox, oy) and the join's nodes
    (jx, jy; `jedges` the join's edges as pairs of them), the inner mesh being
    (ix, iy, itri). Returns (which candidate nodes are kept, the triangles over
    [kept candidates, then the join nodes], and which of them hold a join
    edge). The caller drops what lies on its own land."""
    from scipy.spatial import Delaunay

    jed = np.asarray(jedges, dtype=int).reshape(-1, 2)
    keep = ~inside(ix, iy, itri, ox, oy)
    keep &= segment_distance(ox, oy, jx[jed[:, 0]], jy[jed[:, 0]], jx[jed[:, 1]], jy[jed[:, 1]]) >= margin_m
    for _ in range(rounds):
        k = np.flatnonzero(keep)
        px, py = np.concatenate([ox[k], jx]), np.concatenate([oy[k], jy])
        tri = Delaunay(np.c_[px, py]).simplices
        nj = len(k)
        have = {tuple(e) for e in edges_of(tri).tolist()}
        want = np.sort(jed + nj, axis=1)
        missing = [e for e in want.tolist() if tuple(e) not in have]
        if not missing:
            break
        for a, b in missing:  # drop the candidates in the way
            mx, my = (px[a] + px[b]) / 2, (py[a] + py[b]) / 2
            r = np.hypot(px[a] - px[b], py[a] - py[b]) / 2
            near = np.hypot(ox[k] - mx, oy[k] - my) <= r * 1.0001
            keep[k[near]] = False
        if not any(np.hypot(ox[k] - (px[a] + px[b]) / 2, oy[k] - (py[a] + py[b]) / 2).min(initial=np.inf)
                   <= np.hypot(px[a] - px[b], py[a] - py[b]) / 2 * 1.0001 for a, b in missing):
            raise ValueError(f"{len(missing)} join edges are not in the outer mesh and no node is in their way")
    else:
        raise ValueError("the join's edges could not all be kept")
    tri = tri[~overlaps(px, py, tri, ix, iy, itri)]
    e = np.sort(np.stack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]], axis=1), axis=2) - nj  # join numbering
    jset = {tuple(v) for v in np.sort(jed, axis=1).tolist()}
    holds = np.array([any(tuple(p) in jset for p in t.tolist()) for t in e], dtype=bool)
    return keep, tri, holds
