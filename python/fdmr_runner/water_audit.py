"""Which of a region's water the model covers: every mapped piece of open
water, intertidal flat and marsh in the region, and whether a reach carries
it (the Bay's mesh, a channel or river within its width, a pool's water), so
none is left out unseen. The bio-absorption layer to come will need the
flats and marshes as much as the open water.

The map is OpenStreetMap's (ref:osm), through the Overpass API, in the
region's extent (its published reaches, padded):
- open water: natural=water (lakes, ponds, lagoons, reservoirs, rivers'
  areas, canals' areas), waterway=riverbank, landuse=reservoir or basin;
- intertidal flats: natural=mud, natural=wetland with wetland=tidalflat;
- marsh: natural=wetland with wetland=saltmarsh, marsh, reedbed or swamp;
- salt ponds: landuse=salt_pond.

The Bay and its tidal arms are not water areas in OpenStreetMap but the sea,
bounded by its coastline (natural=coastline ways, land on their left). So the
sea is checked on its own (`coastline`, issue #117), over the box of the
meshes (padded): points on a grid of COAST_GRID_M within COAST_BAND_M of the
coastline are sea or land by which side of the nearest coastline they lie (at
a corner, by both of its sides), and the sea's points no reach covers are
gathered into pieces, as are the land's points inside a mesh that no mapped
open water holds (the coastline closes across a river's mouth, and the river
above it is mapped as water areas). Pieces of at least LISTED_M2 are listed.

Each area is sampled at SAMPLES points inside it (an odd number of edge
crossings; a relation's member ways need not be joined into rings). Its area
is its box's times the share of the box's points inside. A sample is covered
if it lies in a mesh triangle, within a channel's half-width
(or MIN_HALF_WIDTH_M) plus LINE_SLACK_M of a reach's line, or within
POOL_SLACK_M of a pool's water point (or inside its disc). An area's coverage
is the share of its samples covered.

    python -m fdmr_runner.water_audit ../regions/sf-bay-delta <published cycle folder> ../docs/coverage/sf-bay-delta.md

It writes the report and, beside the region, uncovered_water.json: each
uncovered area's samples, for the map to show as water we do not model.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import fdmr_geo
import numpy as np

from fdmr_adapters import osm

SAMPLES = 60  # points inside each area: its coverage to within a few per cent
MIN_HALF_WIDTH_M = 30.0  # a channel or river with no published width counts as 60 m wide
LINE_SLACK_M = 30.0  # mapped banks and modelled lines differ by about this much
POOL_SLACK_M = 60.0  # a pool's water points are 60 m apart (pool_water.POINT_SPACING_M)
LISTED_M2 = 50_000.0  # areas of 5 ha or more are listed one by one; smaller ones are counted
UNCOVERED = 0.5  # an area with less than half its samples covered is listed as uncovered
M_PER_DEG = fdmr_geo.M_PER_DEG  # m per degree of latitude (fdmr_geo)
PAD_DEG = 0.02  # the extent beyond the published reaches

KINDS = {
    "water": ['way["natural"="water"]', 'relation["natural"="water"]', 'way["waterway"="riverbank"]',
              'relation["waterway"="riverbank"]', 'way["landuse"~"^(reservoir|basin)$"]', 'relation["landuse"~"^(reservoir|basin)$"]'],
    "flat": ['way["natural"="mud"]', 'relation["natural"="mud"]', 'way["natural"="wetland"]["wetland"="tidalflat"]',
             'relation["natural"="wetland"]["wetland"="tidalflat"]'],
    "marsh": ['way["natural"="wetland"]["wetland"~"^(saltmarsh|marsh|reedbed|swamp)$"]',
              'relation["natural"="wetland"]["wetland"~"^(saltmarsh|marsh|reedbed|swamp)$"]'],
    "salt_pond": ['way["landuse"="salt_pond"]', 'relation["landuse"="salt_pond"]'],
}
LABEL = {"water": "Open water", "flat": "Intertidal flats", "marsh": "Marsh", "salt_pond": "Salt ponds"}


def edges_of(el: dict) -> list[np.ndarray]:
    """An element's edges as arrays of (lon, lat) points."""
    if el.get("type") == "way" and el.get("geometry"):
        return [np.array([(g["lon"], g["lat"]) for g in el["geometry"]])]
    return [np.array([(g["lon"], g["lat"]) for g in m["geometry"]])
            for m in el.get("members", []) if m.get("type") == "way" and m.get("geometry")]


def inside(px: np.ndarray, py: np.ndarray, edges: list[np.ndarray]) -> np.ndarray:
    """Whether each point is inside the area the edges bound (odd crossings of a ray east)."""
    n = np.zeros(len(px), dtype=np.int64)
    for e in edges:
        if len(e) < 2:
            continue
        x0, y0, x1, y1 = e[:-1, 0], e[:-1, 1], e[1:, 0], e[1:, 1]
        for i in range(0, len(px), 256):
            X, Y = px[i:i + 256, None], py[i:i + 256, None]
            with np.errstate(divide="ignore", invalid="ignore"):
                cross = ((y0 > Y) != (y1 > Y)) & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
            n[i:i + 256] += cross.sum(axis=1)
    return n % 2 == 1


def sample(edges: list[np.ndarray], rng: np.random.Generator, k: int = SAMPLES) -> tuple[np.ndarray, float]:
    """Up to k points inside the area, and its area, m2."""
    allp = np.concatenate(edges)
    w, s, e, n = allp[:, 0].min(), allp[:, 1].min(), allp[:, 0].max(), allp[:, 1].max()
    kx = math.cos(math.radians((s + n) / 2))
    box = (e - w) * kx * M_PER_DEG * (n - s) * M_PER_DEG
    tries = 8 * k
    px, py = rng.uniform(w, e, tries), rng.uniform(s, n, tries)
    ok = inside(px, py, edges)
    pts = np.column_stack([px[ok], py[ok]])[:k]
    return pts, box * ok.mean()


class Coverage:
    """The model's water, as places to test points against."""

    def __init__(self, cycle: Path, extent_of: set[str] | None = None) -> None:
        self.tris = []  # (lon, lat) of each mesh triangle's corners
        segs, half = [], []
        self.pool_pts, self.discs = [], []
        idx = json.loads((cycle / "index.json").read_text(encoding="utf-8"))
        self.extent = [math.inf, math.inf, -math.inf, -math.inf]
        for r in idx["reaches"]:
            f = cycle / "geometry" / f"{r['id']}.json"
            if not f.exists():
                continue
            g = json.loads(f.read_text(encoding="utf-8"))
            self._counts = extent_of is None or r["id"] in extent_of  # does this reach set the box?
            if g.get("dims") == 2 and "lon" in g:
                lon, lat = np.array(g["lon"]), np.array(g["lat"])
                t = np.array(g["triangles"]).reshape(-1, 3)
                self.tris.append(np.stack([np.column_stack([lon[t[:, i]], lat[t[:, i]]]) for i in range(3)], axis=1))
                self._grow(lon, lat)
                continue
            for i, line in enumerate(g.get("lines", [])):
                a = np.array(line, dtype=float)
                if len(a) < 2:
                    continue
                w = (g.get("elements") or [{}] * len(g["lines"]))[i].get("width_m") if g.get("elements") else None
                hw = max(MIN_HALF_WIDTH_M, (w or 0) / 2) + LINE_SLACK_M
                segs.append(np.column_stack([a[:-1], a[1:]]))
                half.append(np.full(len(a) - 1, hw))
                self._grow(a[:, 0], a[:, 1])
            at = {n["id"]: (n["lon"], n["lat"]) for n in g.get("nodes", []) if "lon" in n}
            for p in g.get("pools", []):
                if p.get("points"):
                    self.pool_pts.append(np.array(p["points"], dtype=float))
                else:
                    if "lon" in p:
                        c = (p["lon"], p["lat"])
                    else:
                        q = [at[n] for n in p.get("nodes", []) if n in at]
                        c = (sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)) if q else None
                    if c:
                        self.discs.append((c[0], c[1], math.sqrt(p["area_m2"] / math.pi)))
        self.segs = np.concatenate(segs) if segs else np.zeros((0, 4))
        self.half = np.concatenate(half) if half else np.zeros(0)
        self.tri = np.concatenate(self.tris) if self.tris else np.zeros((0, 3, 2))
        self.pool = np.concatenate(self.pool_pts) if self.pool_pts else np.zeros((0, 2))

    def _grow(self, lon: np.ndarray, lat: np.ndarray) -> None:
        if not self._counts:
            return
        self.extent = [min(self.extent[0], float(np.min(lon))), min(self.extent[1], float(np.min(lat))),
                       max(self.extent[2], float(np.max(lon))), max(self.extent[3], float(np.max(lat)))]

    def bbox(self) -> tuple[float, float, float, float]:
        w, s, e, n = self.extent
        return w - PAD_DEG, s - PAD_DEG, e + PAD_DEG, n + PAD_DEG

    def in_mesh(self, pts: np.ndarray) -> np.ndarray:
        """Whether each point lies in one of the mesh's triangles."""
        out = np.zeros(len(pts), dtype=bool)
        t = self.tri
        if not len(t):
            return out
        for i, (x, y) in enumerate(pts):
            near = (t[:, :, 0].min(1) <= x) & (t[:, :, 0].max(1) >= x) & (t[:, :, 1].min(1) <= y) & (t[:, :, 1].max(1) >= y)
            for a, b, c in t[near]:
                d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if d == 0:
                    continue
                l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
                l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
                if l1 >= -1e-9 and l2 >= -1e-9 and l1 + l2 <= 1 + 1e-9:
                    out[i] = True
                    break
        return out

    def covered(self, pts: np.ndarray) -> np.ndarray:
        """Whether each (lon, lat) point lies in the model's water."""
        out = np.zeros(len(pts), dtype=bool)
        for i, (x, y) in enumerate(pts):
            kx = math.cos(math.radians(y)) * M_PER_DEG
            ky = M_PER_DEG
            # In a mesh triangle (barycentric weights all non-negative).
            if len(self.tri):
                t = self.tri
                near = (t[:, :, 0].min(1) <= x) & (t[:, :, 0].max(1) >= x) & (t[:, :, 1].min(1) <= y) & (t[:, :, 1].max(1) >= y)
                for a, b, c in t[near]:
                    d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                    if d == 0:
                        continue
                    l1 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d
                    l2 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d
                    if l1 >= -1e-9 and l2 >= -1e-9 and l1 + l2 <= 1 + 1e-9:
                        out[i] = True
                        break
                if out[i]:
                    continue
            # Within a line's half-width.
            if len(self.segs):
                s = self.segs
                ax, ay, bx, by = (s[:, 0] - x) * kx, (s[:, 1] - y) * ky, (s[:, 2] - x) * kx, (s[:, 3] - y) * ky
                dx, dy = bx - ax, by - ay
                L2 = dx * dx + dy * dy
                with np.errstate(divide="ignore", invalid="ignore"):
                    f = np.clip(np.where(L2 > 0, -(ax * dx + ay * dy) / L2, 0.0), 0, 1)
                dist = np.hypot(ax + f * dx, ay + f * dy)
                if np.any(dist <= self.half):
                    out[i] = True
                    continue
            # On a pool's water.
            if len(self.pool) and np.min(np.hypot((self.pool[:, 0] - x) * kx, (self.pool[:, 1] - y) * ky)) <= POOL_SLACK_M:
                out[i] = True
                continue
            if any(math.hypot((cx - x) * kx, (cy - y) * ky) <= r for cx, cy, r in self.discs):
                out[i] = True
        return out


COAST_GRID_M = 100.0  # the sea is checked on a grid this fine: a piece of 5 ha is five points
COAST_BAND_M = 3000.0  # within this of the coastline: the Bay's shores and the open coast's


def coast_segments(ways: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The coastline's segments (x0, y0, x1, y1, in metres about the first
    point's latitude), each segment's next one along its way (-1 at a way's
    end), and its previous one."""
    segs, nxt, prv = [], [], []
    n = 0
    for w in ways:
        if len(w) < 2:
            continue
        k = len(w) - 1
        segs.append(np.column_stack([w[:-1], w[1:]]))
        idx = np.arange(n, n + k)
        nxt.append(np.where(np.arange(k) < k - 1, idx + 1, -1))
        prv.append(np.where(np.arange(k) > 0, idx - 1, -1))
        n += k
    if not segs:
        return np.zeros((0, 4)), np.zeros(0, np.int64), np.zeros(0, np.int64)
    return np.concatenate(segs), np.concatenate(nxt), np.concatenate(prv)


def sea_side(px: np.ndarray, py: np.ndarray, segs: np.ndarray, nxt: np.ndarray, prv: np.ndarray, k: int = 12) -> tuple[np.ndarray, np.ndarray]:
    """For each point (same units as segs): whether it is on the sea's side of
    the nearest coastline (land is on a coastline's left), and its distance to
    it. Where the nearest point is a corner, both segments there decide: on a
    left turn the land is the corner's inside (land if left of both), on a
    right turn its outside (land if left of either)."""
    from scipy.spatial import cKDTree

    mid = np.column_stack([(segs[:, 0] + segs[:, 2]) / 2, (segs[:, 1] + segs[:, 3]) / 2])
    k = min(k, len(segs))
    _, cand = cKDTree(mid).query(np.column_stack([px, py]), k=k)
    cand = np.asarray(cand).reshape(len(px), k)
    x0, y0, x1, y1 = (segs[cand, i] for i in range(4))
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.clip(np.where(L2 > 0, ((px[:, None] - x0) * dx + (py[:, None] - y0) * dy) / L2, 0.0), 0.0, 1.0)
    d = np.hypot(x0 + f * dx - px[:, None], y0 + f * dy - py[:, None])
    j = np.argmin(d, axis=1)
    rows = np.arange(len(px))
    seg, fj, dist = cand[rows, j], f[rows, j], d[rows, j]

    def is_left(s: np.ndarray, sub: np.ndarray) -> np.ndarray:
        return (segs[s, 2] - segs[s, 0]) * (py[sub] - segs[s, 1]) - (segs[s, 3] - segs[s, 1]) * (px[sub] - segs[s, 0]) > 0

    land = is_left(seg, rows)
    # At a corner: the segment into it, then the one out of it.
    for at, first, second in ((fj >= 1.0, seg, nxt[seg]), (fj <= 0.0, prv[seg], seg)):
        sub = np.flatnonzero(at & (first >= 0) & (second >= 0))
        if not len(sub):
            continue
        a, b = first[sub], second[sub]
        turn = (segs[a, 2] - segs[a, 0]) * (segs[b, 3] - segs[b, 1]) - (segs[a, 3] - segs[a, 1]) * (segs[b, 2] - segs[b, 0])
        l1, l2 = is_left(a, sub), is_left(b, sub)
        land[sub] = np.where(turn > 0, l1 & l2, l1 | l2)
    return ~land, dist


def pieces(ix: np.ndarray, iy: np.ndarray) -> np.ndarray:
    """Labels of grid points (integer cell indices) joined side to side."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(ix, iy))}
    rows, cols = [], []
    for i, (a, b) in enumerate(zip(ix.tolist(), iy.tolist())):
        for nb in ((a + 1, b), (a, b + 1)):
            j = key.get(nb)
            if j is not None:
                rows.append(i)
                cols.append(j)
    n = len(ix)
    _, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
    return lab


def coastline(cov: "Coverage", get=osm.query, inland: list | None = None) -> dict:
    """The sea inside the coastline against the model's water (the module's
    docstring): the sea's area near the coast, how much a reach covers, the
    uncovered pieces, and the land the mesh covers that no mapped open water
    (`inland`, each a list of edges) holds."""
    w, s, e, n = cov.bbox()
    d = get(f'[out:json][timeout:300];way["natural"="coastline"]({s},{w},{n},{e});out geom;')
    ways = [np.array([(g["lon"], g["lat"]) for g in el["geometry"]]) for el in d.get("elements", []) if el.get("geometry")]
    if not ways:
        return {}
    # The grid over the meshes' box only: the coast beyond it is no reach's.
    t = cov.tri
    w, s = max(w, float(t[:, :, 0].min()) - PAD_DEG), max(s, float(t[:, :, 1].min()) - PAD_DEG)
    e, n = min(e, float(t[:, :, 0].max()) + PAD_DEG), min(n, float(t[:, :, 1].max()) + PAD_DEG)
    lat0 = (s + n) / 2
    kx, ky = math.cos(math.radians(lat0)) * M_PER_DEG, M_PER_DEG
    segs, nxt, prv = coast_segments([np.column_stack([(a[:, 0] - w) * kx, (a[:, 1] - s) * ky]) for a in ways])
    gx = np.arange(0.0, (e - w) * kx, COAST_GRID_M)
    gy = np.arange(0.0, (n - s) * ky, COAST_GRID_M)
    X, Y = np.meshgrid(gx, gy)
    px, py = X.ravel(), Y.ravel()
    ix, iy = (px // COAST_GRID_M).astype(np.int64), (py // COAST_GRID_M).astype(np.int64)
    sea = np.zeros(len(px), bool)
    dist = np.full(len(px), np.inf)
    for i in range(0, len(px), 200_000):
        sl = slice(i, i + 200_000)
        sea[sl], dist[sl] = sea_side(px[sl], py[sl], segs, nxt, prv)
    near = dist <= COAST_BAND_M
    lon, lat = px / kx + w, py / ky + s
    cell = COAST_GRID_M ** 2
    out: dict = {"grid_m": COAST_GRID_M, "band_m": COAST_BAND_M, "ways": len(ways), "box": [round(x, 3) for x in (w, s, e, n)]}
    ws = np.flatnonzero(near & sea)
    cov_w = cov.covered(np.column_stack([lon[ws], lat[ws]]))
    out["sea_m2"] = round(len(ws) * cell)
    out["sea_covered_m2"] = round(int(cov_w.sum()) * cell)
    un = ws[~cov_w]
    out["uncovered"] = listed_pieces(un, ix, iy, lon, lat, cell)
    ls = np.flatnonzero(near & ~sea)
    wet = cov.in_mesh(np.column_stack([lon[ls], lat[ls]])) if len(ls) else np.zeros(0, bool)
    if inland and wet.any():  # a river above the coastline's closing line is water, mapped as areas
        idx = np.flatnonzero(wet)
        plon, plat = lon[ls[idx]], lat[ls[idx]]
        river = np.zeros(len(idx), bool)
        for edges in inland:
            allp = np.concatenate(edges)
            box = (plon >= allp[:, 0].min()) & (plon <= allp[:, 0].max()) & (plat >= allp[:, 1].min()) & (plat <= allp[:, 1].max()) & ~river
            if box.any():
                j = np.flatnonzero(box)
                river[j[inside(plon[j], plat[j], edges)]] = True
        wet[idx[river]] = False
        out["land_in_mesh_mapped_water_m2"] = round(int(river.sum()) * cell)
    out["land_in_mesh_m2"] = round(int(wet.sum()) * cell)
    out["land_in_mesh"] = listed_pieces(ls[wet], ix, iy, lon, lat, cell)
    return out


def listed_pieces(idx: np.ndarray, ix: np.ndarray, iy: np.ndarray, lon: np.ndarray, lat: np.ndarray, cell: float) -> list[dict]:
    """The grid points `idx` as pieces of LISTED_M2 or more: area, centre, and
    a few of its points (for the map), largest first."""
    if not len(idx):
        return []
    lab = pieces(ix[idx], iy[idx])
    out = []
    for k in np.unique(lab):
        m = idx[lab == k]
        if len(m) * cell < LISTED_M2:
            continue
        step = max(1, len(m) // SAMPLES)
        out.append({"area_m2": round(len(m) * cell), "lon": round(float(lon[m].mean()), 5), "lat": round(float(lat[m].mean()), 5),
                    "samples": [[round(float(lon[i]), 5), round(float(lat[i]), 5)] for i in m[::step][:SAMPLES]]})
    return sorted(out, key=lambda r: -r["area_m2"])


DOT_M2 = 100_000.0  # one grey dot on the map for each 10 ha of water no reach carries (FDMR's choice: a scatter, not a fill)
DOTS_MIN = 3  # at least this many for each area listed


def dots(a: dict) -> list[list[float]]:
    """Representative points of the water no reach carries (issue #117), for
    the map to show as grey dots so it is not taken for dry land: from each
    uncovered area of LISTED_M2 or more, and each piece of the sea no reach
    covers, one point per DOT_M2 of its area (at least DOTS_MIN), from its
    samples."""
    out: list[list[float]] = []
    pieces = [r for r in a.get("uncovered", []) if r.get("area_m2", 0) >= LISTED_M2 and r.get("samples")]
    pieces += (a.get("coastline") or {}).get("uncovered", [])
    for r in pieces:
        s = r["samples"]
        n = min(len(s), max(DOTS_MIN, int(r["area_m2"] * (1 - r.get("covered", 0)) / DOT_M2)))
        out += [list(p) for p in s[:: max(1, len(s) // n)][:n]]
    return out


# Land the mesh may treat as water: mapped islands inside its extent.
ISLANDS = ['way["place"~"^(island|islet)$"]', 'relation["place"~"^(island|islet)$"]']


def audit(cycle: Path, get=osm.query, seed: int = 2026, extent_of: set[str] | None = None) -> dict:
    cov = Coverage(cycle, extent_of)
    w, s, e, n = cov.bbox()
    rng = np.random.default_rng(seed)
    kinds: dict[str, dict] = {}
    areas: list[dict] = []
    inland: list = []  # the open water areas' edges, for the coastline check
    for kind, selectors in KINDS.items():
        q = "".join(f"{sel}({s},{w},{n},{e});" for sel in selectors)
        d = get(f"[out:json][timeout:300];({q});out geom;")
        tot = {"count": 0, "area_m2": 0.0, "covered_m2": 0.0, "small_count": 0, "small_area_m2": 0.0, "small_uncovered_m2": 0.0}
        for el in d.get("elements", []):
            edges = edges_of(el)
            if not edges or sum(len(x) for x in edges) < 4:
                continue
            if kind == "water":
                inland.append(edges)
            pts, area = sample(edges, rng)
            if not len(pts) or area <= 0:
                continue
            share = float(cov.covered(pts).mean())
            tot["count"] += 1
            tot["area_m2"] += area
            tot["covered_m2"] += area * share
            tags = el.get("tags", {})
            rec = {"osm": f"{el['type']}/{el['id']}", "kind": kind, "name": tags.get("name"),
                   "tag": tags.get("water") or tags.get("wetland") or tags.get("landuse") or tags.get("natural") or tags.get("waterway"),
                   "area_m2": round(area), "covered": round(share, 2),
                   "lon": round(float(pts[:, 0].mean()), 5), "lat": round(float(pts[:, 1].mean()), 5)}
            if area < LISTED_M2:
                tot["small_count"] += 1
                tot["small_area_m2"] += area
                tot["small_uncovered_m2"] += area * (1 - share)
            if share < UNCOVERED:
                rec["samples"] = [[round(float(x), 5), round(float(y), 5)] for x, y in pts]
                areas.append(rec)
        kinds[kind] = {k: round(v) if isinstance(v, float) else v for k, v in tot.items()}
    areas.sort(key=lambda r: -r["area_m2"] * (1 - r["covered"]))
    # The other way round: islands the mesh covers, so its water flows over land.
    islands = []
    if len(cov.tri):
        q = "".join(f"{sel}({s},{w},{n},{e});" for sel in ISLANDS)
        for el in get(f"[out:json][timeout:300];({q});out geom;").get("elements", []):
            edges = edges_of(el)
            if not edges or sum(len(x) for x in edges) < 4:
                continue
            pts, area = sample(edges, rng)
            if not len(pts) or area <= 0:
                continue
            wet = float(cov.in_mesh(pts).mean())
            if wet >= UNCOVERED:
                islands.append({"osm": f"{el['type']}/{el['id']}", "name": el.get("tags", {}).get("name"), "area_m2": round(area),
                                "in_mesh": round(wet, 2), "lon": round(float(pts[:, 0].mean()), 5), "lat": round(float(pts[:, 1].mean()), 5)})
        islands.sort(key=lambda r: -r["area_m2"])
    coast = coastline(cov, get, inland) if len(cov.tri) else {}
    return {"built": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "cycle": cycle.name, "bbox": [w, s, e, n],
            "kinds": kinds, "uncovered": areas, "islands_in_mesh": islands, "coastline": coast, "attribution": osm.ATTRIBUTION}


def report(a: dict, region: str) -> str:
    km2 = lambda m2: f"{m2 / 1e6:,.2f}"  # noqa: E731
    out = [f"# Water the model covers: {region}", "",
           f"Built {a['built']} by `fdmr_runner.water_audit` from the published cycle {a['cycle']} and OpenStreetMap",
           f"(ref:osm; {a['attribution']}), in the box {', '.join(f'{x:.3f}' for x in a['bbox'])} (west, south, east, north).",
           "How each area is tested is in the module's docstring.", "",
           "| Kind | Areas | Mapped, km² | Covered by a reach, km² | Not covered, km² | Of which in areas under 5 ha |",
           "|---|---|---|---|---|---|"]
    for k, t in a["kinds"].items():
        out.append(f"| {LABEL[k]} | {t['count']} | {km2(t['area_m2'])} | {km2(t['covered_m2'])} | "
                   f"{km2(t['area_m2'] - t['covered_m2'])} | {t['small_count']} areas, {km2(t['small_uncovered_m2'])} km² |")
    big = [r for r in a["uncovered"] if r["area_m2"] >= LISTED_M2]
    out += ["", f"## Uncovered areas of 5 ha or more ({len(big)}), largest uncovered first", "",
            "Covered under half. Each links to OpenStreetMap.", "",
            "| Kind | Name | Tag | Area, km² | Covered | Where (lon, lat) | OSM |", "|---|---|---|---|---|---|---|"]
    for r in big:
        url = f"https://www.openstreetmap.org/{r['osm']}"
        out.append(f"| {LABEL[r['kind']]} | {r['name'] or ''} | {r['tag'] or ''} | {km2(r['area_m2'])} | {r['covered']:.0%} | "
                   f"{r['lon']}, {r['lat']} | [{r['osm']}]({url}) |")
    isl = a.get("islands_in_mesh", [])
    out += ["", f"## Islands the mesh treats as water ({len(isl)})", "",
            "Mapped islands with half or more of their land inside the mesh's triangles: its water flows over them.", "",
            "| Name | Area, km² | In the mesh | Where (lon, lat) | OSM |", "|---|---|---|---|---|"]
    for r in isl:
        out.append(f"| {r['name'] or ''} | {km2(r['area_m2'])} | {r['in_mesh']:.0%} | {r['lon']}, {r['lat']} | "
                   f"[{r['osm']}](https://www.openstreetmap.org/{r['osm']}) |")
    c = a.get("coastline") or {}
    if c:
        out += ["", "## The sea inside the coastline", "",
                f"OpenStreetMap maps the Bay and its tidal arms as sea, bounded by its coastline ({c['ways']} ways here), not as water",
                f"areas. Points every {c['grid_m']:.0f} m within {c['band_m'] / 1000:.0f} km of it, in the meshes' box",
                f"({', '.join(f'{x:.3f}' for x in c.get('box', []))}), are sea or land by which side of the nearest coastline they lie.", "",
                "| | km² |", "|---|---|",
                f"| Sea near the coast | {km2(c['sea_m2'])} |", f"| Covered by a reach | {km2(c['sea_covered_m2'])} |",
                f"| Not covered | {km2(c['sea_m2'] - c['sea_covered_m2'])} |",
                f"| Land inside the mesh (behind the coastline and in no mapped open water) | {km2(c['land_in_mesh_m2'])} |", "",
                f"### Sea no reach covers, pieces of 5 ha or more ({len(c['uncovered'])})", "",
                "| Area, km² | Where (lon, lat) |", "|---|---|"]
        out += [f"| {km2(r['area_m2'])} | {r['lon']}, {r['lat']} |" for r in c["uncovered"]]
        out += ["", f"### Land inside the mesh, pieces of 5 ha or more ({len(c['land_in_mesh'])})", "",
                "| Area, km² | Where (lon, lat) |", "|---|---|"]
        out += [f"| {km2(r['area_m2'])} | {r['lon']}, {r['lat']} |" for r in c["land_in_mesh"]]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("cycle", help="a published cycle folder (holding index.json and geometry/)")
    ap.add_argument("out", help="the report, Markdown")
    ap.add_argument("--extent-of", default="", help="reaches whose extent sets the box (comma-separated); default every reach")
    args = ap.parse_args(argv)
    region_dir = Path(args.region)
    a = audit(Path(args.cycle), extent_of=set(args.extent_of.split(",")) if args.extent_of else None)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(report(a, region_dir.name), encoding="utf-8")
    # Kept beside the region for the map's grey dots (publish; `dots`): the
    # areas listed one by one, with their samples; the smaller ones are in the totals.
    keep = {**a, "uncovered": [r for r in a["uncovered"] if r["area_m2"] >= LISTED_M2]}
    (region_dir / "uncovered_water.json").write_text(json.dumps(keep, separators=(",", ":")) + "\n", encoding="utf-8")
    for k, t in a["kinds"].items():
        print(f"{LABEL[k]}: {t['count']} areas, {t['area_m2'] / 1e6:.1f} km2, {t['covered_m2'] / 1e6:.1f} covered")
    print(f"uncovered areas: {len(a['uncovered'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
