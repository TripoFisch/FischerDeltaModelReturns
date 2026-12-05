"""A ROMS grid's water as a triangle mesh, for the compute engine (issue #113).

The mesh's nodes are the grid's water rho points (the cells' centres, where
ROMS keeps level, temperature and salinity; the current is moved there from
the faces, `grid.to_rho`). Between four neighbouring rho points lies one cell
of the dual grid; each such cell of water is split into two triangles by its
diagonal (Delaunay's triangulation of the points picks it; on a grid of
near-squares it is that split). A triangle is kept where its centre lies in
water: the rho point nearest it is water, and no edge is longer than
`MAX_EDGE` cells (a triangle bridging land).

With a partner (an inner mesh it joins inside its open boundary,
fdmr_plugins.meshjoin), the partner's join nodes are nodes here too, the grid
points inside the partner or within `margin` cells of the join are left out,
and the triangles are made over both (`meshjoin.stitch`): the two meshes meet
node for node along the line. A join node keeps the partner's depth there
(the line's cross-section is then the same from either side); its fields are
interpolated from the water rho points around it (linear on their triangles;
the nearest, outside them).

Boundary edges are land, open sea (on the box's edge: water leaving the
reach), or the join, by `classify`.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .. import meshjoin
from .grid import Grid

MAX_EDGE = 1.6  # cells: a longer edge bridges land (FDMR's choice: a cell's diagonal is 1.41)
MARGIN = 0.5  # cells: grid points nearer the join than this are left out (FDMR's choice: no slivers)


@dataclass
class Mesh:
    lon: np.ndarray
    lat: np.ndarray
    x: np.ndarray  # m, the partner's plane (or a local one)
    y: np.ndarray
    tri: np.ndarray
    depth: np.ndarray  # m, the bed below the datum
    rho: np.ndarray  # each node's rho point (flat index into the window), -1 for a join node
    interp: np.ndarray  # (nodes, 3) rho points a node's values come from (flat), -1 where none
    weight: np.ndarray  # (nodes, 3)
    join: np.ndarray  # the join's edges (node pairs); (0, 2) without a partner
    open: np.ndarray  # the open-sea edges

    def save(self, path) -> None:
        np.savez_compressed(path, **self.__dict__)

    @staticmethod
    def load(path) -> Mesh:
        d = np.load(path)
        return Mesh(**{k: d[k] for k in d.files})

    def at_nodes(self, field: np.ndarray) -> np.ndarray:
        """A field on the window's rho points (..., eta, xi) at the mesh's
        nodes (..., nodes): weighted over each node's rho points, NaN ones left out."""
        f = np.asarray(field, dtype=float)
        flat = f.reshape(*f.shape[:-2], -1)
        idx = np.where(self.interp >= 0, self.interp, 0)
        w = np.where(self.interp >= 0, self.weight, 0.0)
        v = flat[..., idx]  # (..., nodes, 3)
        ok = np.isfinite(v) & (w > 0)
        s = (np.where(ok, v, 0.0) * w).sum(axis=-1)
        c = (ok * w).sum(axis=-1)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(c > 0, s / np.where(c > 0, c, 1.0), np.nan)


def cell_m(g: Grid) -> np.ndarray:
    """Each rho point's cell size (m): the mean distance to its neighbours along the grid."""
    import fdmr_geo

    lat0 = float(np.mean(g.lat))
    x, y = fdmr_geo.xy(g.lon, g.lat, lat0)
    dx = np.hypot(np.diff(x, axis=1), np.diff(y, axis=1))
    dy = np.hypot(np.diff(x, axis=0), np.diff(y, axis=0))
    ex = np.pad(dx, ((0, 0), (0, 1)), mode="edge")
    ey = np.pad(dy, ((0, 1), (0, 0)), mode="edge")
    return (ex + ey) / 2


def _weights(px, py, wx, wy) -> tuple[np.ndarray, np.ndarray]:
    """Linear interpolation weights of points (px, py) on the triangles of
    (wx, wy) (Delaunay's), the nearest point outside them: (n, 3) indices, weights."""
    from scipy.spatial import Delaunay, cKDTree

    d = Delaunay(np.c_[wx, wy])
    s = d.find_simplex(np.c_[px, py])
    idx = np.full((len(px), 3), -1)
    w = np.zeros((len(px), 3))
    ok = s >= 0
    if ok.any():
        T = d.transform[s[ok]]
        b = np.einsum("nij,nj->ni", T[:, :2], np.c_[px, py][ok] - T[:, 2])
        idx[ok] = d.simplices[s[ok]]
        w[ok] = np.c_[b, 1 - b.sum(axis=1)]
    if (~ok).any():
        _, j = cKDTree(np.c_[wx, wy]).query(np.c_[px, py][~ok])
        idx[~ok, 0] = j
        w[~ok, 0] = 1.0
    return idx, w


def build(g: Grid, partner: dict | None = None) -> Mesh:
    """The mesh of the grid's water (see the module's docstring). `partner`:
    the inner mesh's geometry (docs/format.md: lon, lat, x, y, triangles) with
    `join`, its join edges (node pairs in its numbering)."""
    import fdmr_geo

    ne, nx = g.shape
    flat = np.flatnonzero(g.mask.ravel())
    lon, lat = g.lon.ravel()[flat], g.lat.ravel()[flat]
    cell = cell_m(g).ravel()
    if partner is not None:
        plon, plat = np.asarray(partner["lon"], float), np.asarray(partner["lat"], float)
        px_, py_ = np.asarray(partner["x"], float), np.asarray(partner["y"], float)
        to_xy, _ = meshjoin.plane_fit(plon, plat, px_, py_)
        ox, oy = to_xy(lon, lat)
        pj = np.asarray(partner["join"], dtype=int).reshape(-1, 2)
        jn = np.unique(pj)
        jmap = {int(v): i for i, v in enumerate(jn)}
        jx, jy = px_[jn], py_[jn]
        jed = np.vectorize(jmap.get)(pj) if len(pj) else pj
        keep, tri, holds = meshjoin.stitch(ox, oy, jx, jy, jed, px_, py_, np.asarray(partner["triangles"], int),
                                           MARGIN * float(np.median(cell[flat])))
        kept = flat[keep]
        nlon = np.concatenate([g.lon.ravel()[kept], plon[jn]])
        nlat = np.concatenate([g.lat.ravel()[kept], plat[jn]])
        nx_, ny_ = np.concatenate([ox[keep], jx]), np.concatenate([oy[keep], jy])
        rho = np.concatenate([kept, np.full(len(jn), -1)])
        join = jed + len(kept)
    else:
        lat0 = float(np.mean(lat))
        nx_, ny_ = fdmr_geo.xy(lon, lat, lat0)
        from scipy.spatial import Delaunay

        tri = Delaunay(np.c_[nx_, ny_]).simplices
        holds = np.zeros(len(tri), bool)
        nlon, nlat, rho, kept = lon, lat, flat, flat
        join = np.zeros((0, 2), int)
    # Water only: the rho point nearest each triangle's centre is water, and no
    # edge bridges land; a triangle on the join is kept whatever it covers.
    from scipy.spatial import cKDTree

    allx, ally = (to_xy(g.lon.ravel(), g.lat.ravel()) if partner is not None
                  else fdmr_geo.xy(g.lon.ravel(), g.lat.ravel(), float(np.mean(lat))))
    tree = cKDTree(np.c_[allx, ally])
    cx, cy = nx_[tri].mean(axis=1), ny_[tri].mean(axis=1)
    _, near = tree.query(np.c_[cx, cy])
    wet = g.mask.ravel()[near]
    L = np.max(np.stack([np.hypot(nx_[tri[:, i]] - nx_[tri[:, (i + 1) % 3]], ny_[tri[:, i]] - ny_[tri[:, (i + 1) % 3]]) for i in range(3)]), axis=0)
    short = L <= MAX_EDGE * cell[near]
    good = holds | (wet & short)
    tri = tri[good]
    tri = tri[meshjoin.largest_piece(tri)]
    n_all = len(nx_)
    used, tri = meshjoin.subset(n_all, tri)
    nlon, nlat, nx_, ny_, rho = nlon[used], nlat[used], nx_[used], ny_[used], rho[used]
    remap = np.full(n_all, -1)
    remap[used] = np.arange(len(used))
    join = remap[join].reshape(-1, 2)
    join = join[(join >= 0).all(axis=1)]
    # Counter-clockwise.
    cw = (nx_[tri[:, 1]] - nx_[tri[:, 0]]) * (ny_[tri[:, 2]] - ny_[tri[:, 0]]) - (nx_[tri[:, 2]] - nx_[tri[:, 0]]) * (ny_[tri[:, 1]] - ny_[tri[:, 0]]) < 0
    tri[cw] = tri[cw][:, [0, 2, 1]]
    # Values: a grid node its own rho point; a join node from the water around it.
    interp = np.full((len(nx_), 3), -1)
    weight = np.zeros((len(nx_), 3))
    own = rho >= 0
    interp[own, 0] = rho[own]
    weight[own, 0] = 1.0
    if (~own).any():
        wi, ww = _weights(nx_[~own], ny_[~own], allx[flat], ally[flat])
        interp[~own] = np.where(wi >= 0, flat[np.maximum(wi, 0)], -1)
        weight[~own] = ww
    m = Mesh(lon=nlon, lat=nlat, x=nx_, y=ny_, tri=tri, depth=np.zeros(len(nx_)), rho=rho, interp=interp, weight=weight,
             join=join.reshape(-1, 2), open=np.zeros((0, 2), int))
    m.depth = m.at_nodes(g.h)
    if partner is not None and (~own).any():
        # A join node is the partner's own node: its depth too, so the line's
        # cross-section is the same from either side.
        pd = np.asarray(partner.get("depth_m", []), dtype=float)
        if len(pd):
            m.depth[~own] = pd[jn][used[~own] - len(kept)]
    m.open = classify_open(m, g)
    if partner is not None:
        # Land and connectivity screening can remove an edge that Delaunay
        # originally kept. Never publish a silently incomplete join.
        meshjoin.validate_join(partner["x"], partner["y"], partner["triangles"], partner["join"],
                               m.x, m.y, m.tri)
    return m


def classify_open(m: Mesh, g: Grid) -> np.ndarray:
    """Boundary edges on the box's edge (both nodes in the outermost water row
    or column of the window, or beyond): water leaving the reach for the ocean
    outside the box."""
    ne, nx = g.shape
    j, i = np.divmod(np.where(m.rho >= 0, m.rho, 0), nx)
    rim = (m.rho >= 0) & ((j <= 0) | (j >= ne - 1) | (i <= 0) | (i >= nx - 1))
    jset = {tuple(e) for e in np.sort(m.join, axis=1).tolist()}
    out = [e for e in meshjoin.boundary_edges(m.tri).tolist() if rim[e[0]] and rim[e[1]] and tuple(e) not in jset]
    return np.array(out, dtype=int).reshape(-1, 2)


def edges(m: Mesh, partner_id: str | None) -> dict[str, list[list[int]]]:
    """The geometry file's boundary edges that are not land: {"open": ...,
    <partner reach>: the join}."""
    out = {"open": m.open.tolist()}
    if partner_id and len(m.join):
        out[partner_id] = m.join.tolist()
    return out


def geometry(m: Mesh, reach: str, edge_sets: dict, k: np.ndarray | None = None, shores: dict | None = None) -> dict:
    """The reach's geometry file (docs/format.md, 2D), as fdmr_plugins.fvcom.mesh.geometry;
    `shores`, the land edges' bank types (#114), where the region gives them."""
    return {
        "reach": reach, "dims": 2,
        "lon": [round(float(v), 5) for v in m.lon], "lat": [round(float(v), 5) for v in m.lat],
        "x": [round(float(v), 1) for v in m.x], "y": [round(float(v), 1) for v in m.y],
        "depth_m": [round(float(v), 2) for v in m.depth],
        "triangles": m.tri.tolist(),
        "edges": edge_sets,
        **({"diffusivity_m2s": [round(float(v), 3) for v in k]} if k is not None else {}),
        **({"shores": shores} if shores and shores["edges"] else {}),
    }


def diffusivity(m: Mesh, hours: dict[int, dict]) -> np.ndarray:
    """Each node's horizontal diffusivity K (m2/s), as the fvcom plug-in's
    (fdmr_plugins.fvcom.mesh.diffusivity): Okubo's eddies smaller than the
    node's own patch of water (here a third of the triangles around it) plus
    Elder's shear dispersion over the water carried, at its mean current over
    the hours given."""
    from ..fvcom.mesh import DRAG, ELDER, OKUBO, tri_area

    import math

    patch = np.zeros(len(m.x))
    np.add.at(patch, m.tri.ravel(), np.repeat(tri_area(m.x, m.y, m.tri) / 3.0, 3))
    okubo = OKUBO * (np.sqrt(np.clip(patch, 1.0, None)) * 100.0) ** 1.15 * 1e-4
    shear, n = np.zeros(len(m.x)), 0
    for h in hours.values():
        speed = np.hypot(np.nan_to_num(h["u"]), np.nan_to_num(h["v"]))
        depth = np.clip(m.depth + np.nan_to_num(h["level"]), 0.0, None)
        shear += ELDER * depth * math.sqrt(DRAG) * speed
        n += 1
    return okubo + (shear / n if n else 0.0)
