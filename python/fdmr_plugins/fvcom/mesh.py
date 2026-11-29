"""Cutting and coarsening an FVCOM mesh for the compute engine.

NOAA's mesh is far finer than a browser needs (San Francisco Bay's: 54,120
nodes, 102,264 triangles). The coarse mesh is built from a subset of its own
nodes: shoreline nodes first, then the rest, each kept only if no kept node is
closer than its spacing. Spacing follows the size of NOAA's own triangles
there (`k` times it, within limits), so narrow straits keep several nodes
across while open water thins out. The kept nodes are triangulated, triangles
whose centre falls on land are dropped, and only the one connected body of
water is kept (creeks too narrow to keep break off and go).

Two things keep the coarse mesh true to NOAA's water (issues #117, #47):
- islands: every hole in NOAA's mesh (an island, or land the region cuts out)
  keeps `HOLE_NODES` nodes spread round its shore (all of them if it has
  fewer), and no coarse triangle may hold a point inside it, so the coarse
  triangles close round it instead of running over it;
- narrow water: where the coarse triangles miss a piece of NOAA's water of
  `native_m2` or more (a tidal river, a slough, a harbour channel too narrow
  for the spacing), that piece keeps NOAA's own nodes, and the mesh is made
  again, up to `REPAIR_ROUNDS` times.

Each coarse node stands for the water nearest to it: values move to the coarse
mesh as area-weighted means of NOAA's triangles (currents) and nodes (level,
temperature, salinity) in that patch.

Boundary edges of the coarse mesh are land, open sea (water leaves the system),
or a handoff to another reach, each set by the region (see `classify`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass
class Fine:
    x: np.ndarray  # m, the file's own projection
    y: np.ndarray
    lon: np.ndarray
    lat: np.ndarray
    tri: np.ndarray  # (n, 3), 0-based
    depth: np.ndarray  # m below datum, at nodes
    node_area: np.ndarray  # m2 (FVCOM's art1)


@dataclass
class Coarse:
    fine_node: np.ndarray  # each coarse node's fine node index
    lon: np.ndarray
    lat: np.ndarray
    x: np.ndarray
    y: np.ndarray
    tri: np.ndarray  # (m, 3)
    depth: np.ndarray  # m, patch mean
    el_owner: np.ndarray  # coarse node of each fine triangle, -1 outside
    node_owner: np.ndarray  # coarse node of each fine node, -1 outside
    el_area: np.ndarray  # m2 of each fine triangle
    node_area: np.ndarray  # m2 of each fine node's control area
    node_depth: np.ndarray | None = None  # m, NOAA's own depth at each coarse node's fine node (not the patch mean)
    el_near: np.ndarray | None = None  # for a node owning no fine triangle, the one nearest it; else -1
    el_depth: np.ndarray | None = None  # m, each fine triangle's still depth (the mean of its nodes'), for the views (#111)
    el_nodes: np.ndarray | None = None  # each fine triangle's three nodes

    def with_triangles(self, fine: Fine) -> None:
        """Keep the fine triangles' nodes and still depths (for the currents'
        views, fdmr_plugins.fvcom.fields.views_of), in a mesh made without them."""
        self.el_nodes = fine.tri.astype(np.int32)
        self.el_depth = fine.depth[fine.tri].mean(axis=1).astype(np.float32)

    def save(self, path: Path) -> None:
        np.savez_compressed(path, **self.__dict__)

    @staticmethod
    def load(path: Path) -> Coarse:
        d = np.load(path)
        c = Coarse(**{k: d[k] for k in d.files})
        if c.node_depth is None:  # made before it was kept
            c.node_depth = c.depth
        return c


def read_fine(path: Path) -> Fine:
    import h5py

    with h5py.File(path, "r") as f:
        lon = f["lon"][:].astype(float)
        return Fine(
            x=f["x"][:].astype(float), y=f["y"][:].astype(float),
            lon=np.where(lon > 180, lon - 360, lon), lat=f["lat"][:].astype(float),
            tri=f["nv"][:].T.astype(np.int64) - 1, depth=f["h"][:].astype(float), node_area=f["art1"][:].astype(float),
        )


def tri_area(x: np.ndarray, y: np.ndarray, t: np.ndarray) -> np.ndarray:
    return 0.5 * np.abs((x[t[:, 1]] - x[t[:, 0]]) * (y[t[:, 2]] - y[t[:, 0]]) - (x[t[:, 2]] - x[t[:, 0]]) * (y[t[:, 1]] - y[t[:, 0]]))


def edges_of(t: np.ndarray) -> np.ndarray:
    """Every triangle's three edges, each as a sorted node pair: (3n, 2)."""
    return np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)


def boundary_edges(t: np.ndarray) -> np.ndarray:
    e, n = np.unique(edges_of(t), axis=0, return_counts=True)
    return e[n == 1]


def boundary_pieces(t: np.ndarray, x: np.ndarray, y: np.ndarray) -> list[tuple[np.ndarray, float]]:
    """The mesh's boundary as connected pieces of boundary edges, each with its
    nodes and length (m), longest first: the outer shore first, then each hole
    (an island) in the water."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    be = boundary_edges(t)
    if not len(be):
        return []
    n = int(be.max()) + 1
    _, label = connected_components(coo_matrix((np.ones(len(be)), (be[:, 0], be[:, 1])), shape=(n, n)), directed=False)
    lab = label[be[:, 0]]
    length = np.hypot(x[be[:, 0]] - x[be[:, 1]], y[be[:, 0]] - y[be[:, 1]])
    out = [(np.unique(be[lab == k]), float(length[lab == k].sum())) for k in np.unique(lab)]
    return sorted(out, key=lambda p: -p[1])


def missed_pieces(fine: Fine, keep: np.ndarray, c_x: np.ndarray, c_y: np.ndarray, c_tri: np.ndarray) -> list[tuple[np.ndarray, float]]:
    """The fine triangles in `keep` that no coarse triangle covers (by their
    centres), as pieces joined at shared nodes: (fine triangles, area m2),
    largest first."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    idx = np.flatnonzero(keep)
    cx, cy = fine.x[fine.tri[idx]].mean(axis=1), fine.y[fine.tri[idx]].mean(axis=1)
    idx = idx[Locator(c_x, c_y, c_tri).find(cx, cy) < 0]
    if not len(idx):
        return []
    m = len(idx)
    rows = np.repeat(np.arange(m), 3)
    a = coo_matrix((np.ones(3 * m), (rows, fine.tri[idx].ravel() + m)), shape=(m + len(fine.x),) * 2)
    _, label = connected_components(a, directed=False)
    label = label[:m]
    area = tri_area(fine.x, fine.y, fine.tri[idx])
    out = [(idx[label == k], float(area[label == k].sum())) for k in np.unique(label)]
    return sorted(out, key=lambda p: -p[1])


def poisson_pick(x: np.ndarray, y: np.ndarray, order: np.ndarray, spacing: np.ndarray, cell: float) -> np.ndarray:
    """Greedy: walk `order`, keeping a node unless a kept one is nearer than the
    smaller of their spacings."""
    grid: dict[tuple[int, int], list[int]] = {}
    kept = []
    for i in order:
        r = spacing[i]
        gx, gy, span = int(x[i] // cell), int(y[i] // cell), int(np.ceil(r / cell))
        clear = True
        for ix in range(gx - span, gx + span + 1):
            for iy in range(gy - span, gy + span + 1):
                for j in grid.get((ix, iy), ()):
                    if (x[j] - x[i]) ** 2 + (y[j] - y[i]) ** 2 < min(r, spacing[j]) ** 2:
                        clear = False
                        break
                if not clear:
                    break
            if not clear:
                break
        if clear:
            kept.append(i)
            grid.setdefault((gx, gy), []).append(i)
    return np.array(kept, dtype=np.int64)


class Locator:
    """Which fine triangle holds a point (or -1)."""

    def __init__(self, x: np.ndarray, y: np.ndarray, tri: np.ndarray) -> None:
        from scipy.spatial import cKDTree

        self.x, self.y, self.tri = x, y, tri
        self.tree = cKDTree(np.c_[x[tri].mean(axis=1), y[tri].mean(axis=1)])

    def find(self, px: np.ndarray, py: np.ndarray, k: int = 12) -> np.ndarray:
        k = min(k, len(self.tri))  # a small mesh has fewer triangles than that
        _, idx = self.tree.query(np.c_[px, py], k=k)
        idx = np.asarray(idx).reshape(len(px), k)
        found = np.full(len(px), -1)
        x, y = self.x, self.y
        for j in range(idx.shape[1]):
            t = self.tri[idx[:, j]]
            x1, y1, x2, y2, x3, y3 = x[t[:, 0]], y[t[:, 0]], x[t[:, 1]], y[t[:, 1]], x[t[:, 2]], y[t[:, 2]]
            d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
            a = ((y2 - y3) * (px - x3) + (x3 - x2) * (py - y3)) / d
            b = ((y3 - y1) * (px - x3) + (x1 - x3) * (py - y3)) / d
            hit = (found < 0) & (a >= -1e-9) & (b >= -1e-9) & (a + b <= 1 + 1e-9)
            found[hit] = idx[hit, j]
        return found


def largest_piece(tri: np.ndarray) -> np.ndarray:
    """The triangles of the largest edge-connected piece."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    e = edges_of(tri)
    owner = np.tile(np.arange(len(tri)), 3)
    key = e[:, 0] * (int(e.max()) + 1) + e[:, 1]
    o = np.argsort(key, kind="stable")
    same = key[o][1:] == key[o][:-1]
    a = coo_matrix((np.ones(same.sum()), (owner[o][:-1][same], owner[o][1:][same])), shape=(len(tri), len(tri)))
    _, label = connected_components(a, directed=False)
    return tri[label == np.bincount(label).argmax()]


HOLE_NODES = 5  # nodes kept round each island's shore (FDMR's choice: the fewest that close a ring of triangles round it)
REPAIR_ROUNDS = 4  # times the mesh is made again with missed narrow water given NOAA's own nodes


def inside_ring(px: np.ndarray, py: np.ndarray, ring: np.ndarray) -> np.ndarray:
    """Whether each point is inside a closed ring of (x, y) corners (odd crossings of a ray east)."""
    r = np.asarray(ring, dtype=float)
    x0, y0 = r[:, 0], r[:, 1]
    x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    X, Y = np.asarray(px, dtype=float)[:, None], np.asarray(py, dtype=float)[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        cross = ((y0 > Y) != (y1 > Y)) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
    return cross.sum(axis=1) % 2 == 1


def on_land(fine: Fine, outlines: list) -> np.ndarray:
    """Fine triangles whose centre lies inside any of the outlines (rings of
    [lon, lat]): land the region cuts out of NOAA's water."""
    out = np.zeros(len(fine.tri), dtype=bool)
    clon, clat = fine.lon[fine.tri].mean(axis=1), fine.lat[fine.tri].mean(axis=1)
    for ring in outlines:
        r = np.asarray(ring, dtype=float)
        near = (clon >= r[:, 0].min()) & (clon <= r[:, 0].max()) & (clat >= r[:, 1].min()) & (clat <= r[:, 1].max())
        idx = np.flatnonzero(near)
        out[idx[inside_ring(clon[idx], clat[idx], r)]] = True
    return out


def spread_out(x: np.ndarray, y: np.ndarray, ids: np.ndarray, n: int) -> np.ndarray:
    """n of the points (all if fewer), each the farthest from those chosen before."""
    if len(ids) <= n:
        return ids
    chosen = [0]
    d = np.hypot(x - x[0], y - y[0])
    while len(chosen) < n:
        j = int(np.argmax(d))
        chosen.append(j)
        d = np.minimum(d, np.hypot(x - x[j], y - y[j]))
    return ids[chosen]


def triangulate(fine: Fine, el: np.ndarray, order: np.ndarray, spacing: np.ndarray, min_m: float,
                land: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """The picked nodes and their triangles over the water `el`: Delaunay's,
    less those whose centre is on land or that hold a point of `land` (x, y:
    one inside each island), keeping the largest connected piece."""
    from scipy.spatial import Delaunay

    pick = poisson_pick(fine.x, fine.y, order, spacing, min_m)
    tri = Delaunay(np.c_[fine.x[pick], fine.y[pick]]).simplices
    p = pick[tri]
    tri = tri[Locator(fine.x, fine.y, el).find(fine.x[p].mean(axis=1), fine.y[p].mean(axis=1)) >= 0]
    if land is not None and len(land):
        hit = Locator(fine.x[pick], fine.y[pick], tri).find(land[:, 0], land[:, 1])
        tri = np.delete(tri, np.unique(hit[hit >= 0]), axis=0)
    return pick, largest_piece(tri)


def island_points(fine: Fine, el: np.ndarray, pieces: list[tuple[np.ndarray, float]]) -> np.ndarray:
    """A point inside each hole in the water (x, y): the mean of its shore
    nodes, where that is not itself water (a hole too bent for it is left to
    its shore nodes alone)."""
    pts = np.array([[fine.x[n].mean(), fine.y[n].mean()] for n, _ in pieces[1:]]).reshape(-1, 2)
    if not len(pts):
        return pts
    return pts[Locator(fine.x, fine.y, el).find(pts[:, 0], pts[:, 1]) < 0]


def coarsen(fine: Fine, keep: np.ndarray, k: float, min_m: float, max_m: float, native_m2: float | None = None,
            report: list | None = None) -> Coarse:
    """A coarse mesh of the fine triangles flagged in `keep`. With `native_m2`,
    each piece of that water of at least this area (m2) that the coarse
    triangles miss keeps NOAA's own nodes (the module's docstring); `report`,
    if given, gets one (centre lon, lat, area m2, nodes added) per piece."""
    from scipy.spatial import cKDTree

    el = fine.tri[keep]
    used = np.unique(el)
    pieces = boundary_pieces(el, fine.x, fine.y)
    border = np.unique(np.concatenate([p for p, _ in pieces])) if pieces else np.zeros(0, np.int64)
    spacing = np.clip(k * np.sqrt(2 * fine.node_area), min_m, max_m)
    for nodes, _ in pieces[1:]:  # the holes: islands in the water
        spacing[spread_out(fine.x[nodes], fine.y[nodes], nodes, HOLE_NODES)] = 0.0  # always kept
    inner = np.setdiff1d(used, border)
    order = np.concatenate([border[np.argsort(spacing[border], kind="stable")], inner[np.argsort(spacing[inner], kind="stable")]])
    land = island_points(fine, el, pieces)
    pick, tri = triangulate(fine, el, order, spacing, min_m, land)
    tried: set[int] = set()
    for _ in range(REPAIR_ROUNDS if native_m2 is not None else 0):
        add = []
        for tris, area in missed_pieces(fine, keep, fine.x[pick], fine.y[pick], tri):
            if area < native_m2:
                break
            nodes = np.unique(fine.tri[tris])
            if set(nodes.tolist()) <= tried:  # given its nodes before and still cut off: not part of the body of water
                continue
            add.append(nodes)
            if report is not None:
                report.append((float(fine.lon[nodes].mean()), float(fine.lat[nodes].mean()), area, len(nodes)))
        if not add:
            break
        native = np.unique(np.concatenate(add))
        tried |= set(native.tolist())
        spacing[native] = 0.0  # always kept, and never in another's way
        pick, tri = triangulate(fine, el, order, spacing, min_m, land)
    used_c = np.unique(tri)
    remap = np.full(len(pick), -1)
    remap[used_c] = np.arange(len(used_c))
    pick, tri = pick[used_c], remap[tri]
    # Orient every triangle counter-clockwise.
    x, y = fine.x[pick], fine.y[pick]
    cw = (x[tri[:, 1]] - x[tri[:, 0]]) * (y[tri[:, 2]] - y[tri[:, 0]]) - (x[tri[:, 2]] - x[tri[:, 0]]) * (y[tri[:, 1]] - y[tri[:, 0]]) < 0
    tri[cw] = tri[cw][:, [0, 2, 1]]
    # Each fine triangle and node inside the coarse mesh belongs to its nearest coarse node.
    inside_el = np.zeros(len(fine.tri), bool)
    inside_el[np.flatnonzero(keep)] = True
    cloc = Locator(x, y, tri)
    cx, cy = fine.x[fine.tri].mean(axis=1), fine.y[fine.tri].mean(axis=1)
    inside_el &= cloc.find(cx, cy) >= 0
    near = cKDTree(np.c_[x, y])
    el_owner = np.where(inside_el, near.query(np.c_[cx, cy])[1], -1)
    node_in = np.zeros(len(fine.x), bool)
    node_in[np.unique(fine.tri[inside_el])] = True
    node_owner = np.where(node_in, near.query(np.c_[fine.x, fine.y])[1], -1)
    # Every coarse node keeps at least its own fine node, and the fine triangle
    # nearest it: a shoreline node whose surrounding triangles fall just outside
    # the coarse mesh would otherwise get no value at all.
    node_owner[pick] = np.arange(len(pick))
    # A node that owns no triangle (where NOAA's own nodes are kept, as in a
    # narrow channel, each triangle's centre is nearer another) takes the
    # value of the fine triangle nearest it (`el_near`).
    empty = np.bincount(el_owner[el_owner >= 0], minlength=len(pick)) == 0
    kept = np.flatnonzero(keep)
    _, j = cKDTree(np.c_[cx[kept], cy[kept]]).query(np.c_[x, y])
    el_near = np.where(empty, kept[j], -1)
    c = Coarse(fine_node=pick, lon=fine.lon[pick], lat=fine.lat[pick], x=x, y=y, tri=tri,
               depth=np.zeros(len(pick)), el_owner=el_owner, node_owner=node_owner,
               el_area=tri_area(fine.x, fine.y, fine.tri), node_area=fine.node_area, node_depth=fine.depth[pick], el_near=el_near)
    c.with_triangles(fine)
    c.depth = node_mean(c, fine.depth)
    return c


def node_mean(c: Coarse, values: np.ndarray) -> np.ndarray:
    """A field at fine nodes as the area-weighted mean over each coarse node's patch."""
    ok = c.node_owner >= 0
    w = np.bincount(c.node_owner[ok], weights=c.node_area[ok], minlength=len(c.x))
    s = np.bincount(c.node_owner[ok], weights=(values * c.node_area)[ok], minlength=len(c.x))
    return np.where(w > 0, s / np.where(w > 0, w, 1), np.nan)


def element_mean(c: Coarse, values: np.ndarray) -> np.ndarray:
    """A field at fine triangles (such as currents) as the area-weighted mean over each patch."""
    ok = c.el_owner >= 0
    w = np.bincount(c.el_owner[ok], weights=c.el_area[ok], minlength=len(c.x))
    s = np.bincount(c.el_owner[ok], weights=(values * c.el_area)[ok], minlength=len(c.x))
    near = np.full(len(c.x), np.nan)
    if c.el_near is not None:  # a node owning no triangle: the nearest one's value
        has = c.el_near >= 0
        near[has] = np.asarray(values)[c.el_near[has]]
    return np.where(w > 0, s / np.where(w > 0, w, 1), near)


def classify(c: Coarse, open_sea: dict, handoffs: list[dict]) -> dict[str, list[list[int]]]:
    """Boundary edges that are not land: {"open": [[a, b], ...], <handoff id>: [...]}.

    `open_sea`: an edge is open sea if both its nodes lie west of `west_of`
    (degrees) and deeper than `deeper_than_m` in NOAA's own depth at the node
    (not the patch mean, which takes in deeper water offshore): the coast is
    shallow there, the open boundary of NOAA's mesh is not.
    Each handoff: an edge is that handoff's if both nodes lie east of its
    `east_of` (degrees), that is, on the cut the reach ends at.
    """
    out: dict[str, list[list[int]]] = {"open": []}
    depth = c.node_depth if c.node_depth is not None else c.depth
    for a, b in boundary_edges(c.tri).tolist():
        for h in handoffs:
            if c.lon[a] > h["east_of"] and c.lon[b] > h["east_of"]:
                out.setdefault(h["id"], []).append([a, b])
                break
        else:
            if (c.lon[a] < open_sea["west_of"] and c.lon[b] < open_sea["west_of"]
                    and depth[a] > open_sea["deeper_than_m"] and depth[b] > open_sea["deeper_than_m"]):
                out["open"].append([a, b])
    return out


def shore_types(c: Coarse, edges: dict[str, list[list[int]]], lines: list[dict], esi_to_bank: dict[str, str],
                near_m: float) -> dict:
    """Each land edge's bank type (issue #114): the shoreline class (an ESI
    class) of the line nearest the edge's middle, within `near_m`, as its
    bank type by `esi_to_bank`. Lines: {"esi", "line": [[lon, lat], ...]}.
    Returns {"edges": [[a, b], ...], "types": [bank id, ...]} for the edges
    typed; an edge whose class no bank type lists, or that no line comes near,
    is left out (nothing strands there)."""
    from scipy.spatial import cKDTree

    if not lines:
        return {"edges": [], "types": []}
    lat0 = float(np.mean(c.lat))
    kx = np.cos(np.radians(lat0)) * 111_320.0
    pts, cls = [], []
    for ln in lines:
        a = np.asarray(ln["line"], dtype=float)
        for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
            n = max(1, int(np.hypot((x1 - x0) * kx, (y1 - y0) * 111_320.0) / 20.0))
            f = np.arange(n) / n
            pts.append(np.c_[(x0 + f * (x1 - x0)) * kx, (y0 + f * (y1 - y0)) * 111_320.0])
            cls += [ln["esi"]] * n
    tree = cKDTree(np.concatenate(pts))
    taken = {tuple(sorted(e)) for es in edges.values() for e in es}
    land = [tuple(e) for e in boundary_edges(c.tri).tolist() if tuple(sorted(e)) not in taken]
    if not land:
        return {"edges": [], "types": []}
    mid = np.array([[(c.lon[a] + c.lon[b]) / 2 * kx, (c.lat[a] + c.lat[b]) / 2 * 111_320.0] for a, b in land])
    d, j = tree.query(mid)
    out_e, out_t = [], []
    for (a, b), dd, jj in zip(land, d, j):
        bank = esi_to_bank.get(cls[jj]) if dd <= near_m else None
        if bank:
            out_e.append([int(a), int(b)])
            out_t.append(bank)
    return {"edges": out_e, "types": out_t}


def geometry(c: Coarse, reach: str, edges: dict[str, list[list[int]]], k: np.ndarray | None = None,
             shores: dict | None = None, mouth: dict | None = None) -> dict:
    """The reach's geometry file (docs/format.md, 2D); `k`, each node's
    horizontal diffusivity (m2/s, `diffusivity`), where worked out; `shores`,
    the land edges' bank types (`shore_types`), where the region gives them."""
    return {
        "reach": reach, "dims": 2,
        "lon": [round(float(v), 5) for v in c.lon], "lat": [round(float(v), 5) for v in c.lat],
        "x": [round(float(v), 1) for v in c.x], "y": [round(float(v), 1) for v in c.y],
        "depth_m": [round(float(v), 2) for v in c.depth],
        "triangles": c.tri.tolist(),
        "edges": edges,
        **({"diffusivity_m2s": [round(float(v), 3) for v in k]} if k is not None else {}),
        **({"shores": shores} if shores and shores["edges"] else {}),
        **({"mouth": mouth} if mouth else {}),
    }


OKUBO = 0.0103  # Okubo's K = 0.0103 L^1.15, cm2/s with L in cm (Okubo 1971, ref:okubo1971)
ELDER = 5.93  # Elder's K = 5.93 H u* (Elder 1959, ref:elder1959; Fischer et al. 1979, ref:fischer1979)
DRAG = 0.0025  # bed drag coefficient Cd, u* = sqrt(Cd) |u| (Fischer et al. 1979, ref:fischer1979)


def diffusivity(c: Coarse, hours: dict[int, dict]) -> np.ndarray:
    """Each coarse node's horizontal diffusivity K, m2/s: mixing the
    depth-averaged mesh does not resolve, as the sum of two parts:

    - eddies smaller than the node's own patch of water: Okubo's
      K = 0.0103 L^1.15 (cgs), L the patch's size (the square root of its
      area, from NOAA's nodes it stands for);
    - the vertical shear the depth average hides: Elder's K = 5.93 H u*,
      u* = sqrt(Cd) |u|, Cd = 0.0025, at the node's water depth H (still
      depth plus level) and current, averaged over the hours given (the tides).

    The same two relations whose Bay-wide median was the one value used before
    (1.1 m2/s), now at each node: the coarse open sea and the narrow,
    fast straits each get their own.

    Offshore (issue #106, checked 29 Nov 2026 on the mesh out to NOAA's ocean
    edge): the patches on the open sea are 840 m across at the median
    and 3.2 km at most, against 380 m and 1 km in the Bay, so Okubo's part is
    0.47 m2/s at the median and 2.2 m2/s at most. Okubo's diagram was drawn
    from dye and drifter releases from about 10 m to 1,000 km across, so
    these patch sizes lie well inside it, and its values at 1-3 km (about 1
    m2/s) are what it gives there."""
    owned = c.node_owner >= 0
    patch = np.bincount(c.node_owner[owned], weights=c.node_area[owned], minlength=len(c.x))
    size_cm = np.sqrt(np.clip(patch, 1.0, None)) * 100.0
    okubo = OKUBO * size_cm**1.15 * 1e-4
    shear = np.zeros(len(c.x))
    n = 0
    for h in hours.values():
        speed = np.hypot(np.nan_to_num(h["u"]), np.nan_to_num(h["v"]))
        depth = np.clip(c.depth + np.nan_to_num(h["level"]), 0.0, None)
        shear += ELDER * depth * math.sqrt(DRAG) * speed
        n += 1
    return okubo + (shear / n if n else 0.0)


def subset(c: Coarse, keep_tri: np.ndarray) -> tuple[Coarse, np.ndarray]:
    """The coarse mesh cut to the triangles in `keep_tri` (a mask), its nodes
    renumbered; the fine triangles and nodes the cut-off nodes stood for
    belong to none. Returns the mesh and each kept node's old index."""
    used = np.unique(c.tri[keep_tri])
    remap = np.full(len(c.x), -1)
    remap[used] = np.arange(len(used))
    own = lambda a: np.where(a >= 0, remap[np.maximum(a, 0)], -1)  # noqa: E731
    out = Coarse(fine_node=c.fine_node[used], lon=c.lon[used], lat=c.lat[used], x=c.x[used], y=c.y[used], tri=remap[c.tri[keep_tri]],
                 depth=c.depth[used], el_owner=own(c.el_owner), node_owner=own(c.node_owner), el_area=c.el_area, node_area=c.node_area,
                 node_depth=None if c.node_depth is None else c.node_depth[used], el_near=None if c.el_near is None else c.el_near[used])
    return out, used
