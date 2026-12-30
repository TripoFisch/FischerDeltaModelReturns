"""Flooded areas: a block type of their own (docs/contract.md, `flooded-area`).

A flooded area is a shallow basin joined to channels through breaches: a
flooded island, a marsh, a forebay. Its water spreads, circulates and is
stirred by the wind, so it is solved in two dimensions
(`fdmr_math::shallow2d`), on a square grid, as a block in the 1D network
(`fdmr_math::saint_venant::Flooded`). This module builds that grid from a
place's data:

- the water: the cells holding the place's mapped water (points spread over
  it, `pool_water.json`), with any enclosed gaps filled;
- the bed: from a bathymetry source where one is given. Otherwise from the
  basin's own area against level (such as DWR's RESERVOIR_VOL table), laid
  out so the deepest water lies farthest from the shore. That keeps the
  basin's volume and area at every level, and assumes only where the depth
  lies, which is listed as an assumption;
- the breaches: at the nodes the basin joins, along its edge nearest each
  node, as wide as its opening's area (DWR's coefficient, m²) over its depth;
- the vegetation: a type and a cover per cell, from a mapped cover (the
  share of a map's pixels in each cell that are the type's class); each type
  has its drag per unit depth at full cover, from its source. Uptake by each
  type of each substance goes with the type, for the laws to come;
- the wind: a measured series, east and north at 10 m, made hourly from a
  station's readings and given to the block step by step.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

KX, KY = 87_700.0, 111_000.0  # m per degree of longitude and latitude at 38 N
DROP_M = 0.5  # m: water lies at least this below the bank passed to reach it (FDMR's choice)
NEAR_M = 250.0  # m: water past a bank belongs to a channel whose mapped water is within this (FDMR's choice for #125's rule, which took DWR's lines as up to 150 m off their channels: that was 3DEP's stretched ground, #164)
ON_LINE_M = 50.0  # m: mapped water is the network's where a piece of it lies this near a channel's line (FDMR's choice: on true ground DWR's lines lie on their water; a pond inside a levee 80 m from the line is not the network's)
INTO_WATER_M = 30.0  # m: a bank's walk goes this far into the mapped water before its crest is taken (FDMR's choice: about three 11 m ground cells, as a mapped outline may cover a levee's water side or crest)
WEST, EAST, SOUTH, NORTH = 0, 1, 2, 3


@dataclass
class Block:
    """A flooded area's grid, as `fdmr_py.saint_venant_run` takes it."""

    nx: int
    ny: int
    dx: float
    bed: list  # m per cell, NaN for land
    manning: list
    breaches: list  # (node, [(cell, side)])
    lon0: float
    lat0: float
    assumptions: list
    kind: list = field(default_factory=list)  # per cell: an index into `vegetation`, -1 for none; empty for none at all
    cover: list = field(default_factory=list)  # per cell, 0 to 1
    vegetation: list = field(default_factory=list)  # (name, drag per unit depth at full cover, 1/m)

    def spec(self, wind: tuple = (-1, -1)) -> tuple:
        """The block as the binding takes it; `wind` names the block's
        parameters giving the wind east and north (-1 for none)."""
        breaches = [(b[0], b[1], list(b[2]) if len(b) > 2 else []) for b in self.breaches]
        return (self.nx, self.ny, self.dx, self.bed, self.manning, breaches, wind,
                (self.kind, self.cover, self.vegetation))

    def where(self, c: int, *, longitude_m: float = KX) -> tuple:
        """Cell centre (lon, lat), using the same longitude scale as its source grid.

        Ordinary pool grids use KX. Terrain grids use the source rectangle's
        latitude, which can differ from the centre of an aggregated block.
        """
        i, j = c % self.nx, c // self.nx
        return (self.lon0 + (i + 0.5) * self.dx / longitude_m, self.lat0 + (j + 0.5) * self.dx / KY)


@dataclass
class Layout:
    """Where a flooded area's water goes, cell by cell (#174), in the order
    our solver counts it (`fdmr_math::saint_venant::Layout`, the binding's
    `SaintVenant.block_layout`): its cells with a bed (grid numbers), its
    faces between two of them (the west or south cell and the east or north
    one, as indices into `cells`), and its breaches' faces (breach, cell,
    +1 where water passing east or north comes in)."""

    cells: np.ndarray
    face_a: np.ndarray
    face_b: np.ndarray
    bank_breach: np.ndarray
    bank_cell: np.ndarray
    bank_sign: np.ndarray

    @property
    def faces(self) -> int:
        return len(self.face_a)


def layout(spec: tuple) -> Layout:
    """A flooded area's `Layout` from its spec (`Block.spec()`, as a network
    holds it): the cells with a bed in grid order; the x faces row by row,
    then the y faces, between two cells with a bed and not a breach's; then
    each breach's faces in turn."""
    nx, ny, _, bed, _, breaches_ = spec[:6]
    has = np.isfinite(np.asarray(bed, dtype=float))
    index = np.full(nx * ny, -1, dtype=int)
    cells = np.flatnonzero(has)
    index[cells] = np.arange(len(cells))
    bank, on_breach = [], set()
    for k, (_, faces, *_) in enumerate(breaches_):
        for c, side in faces:
            i, j = c % nx, c // nx
            f = {WEST: j * (nx + 1) + i, EAST: j * (nx + 1) + i + 1,
                 SOUTH: (nx + 1) * ny + j * nx + i, NORTH: (nx + 1) * ny + (j + 1) * nx + i}[side]
            on_breach.add(f)
            bank.append((k, int(index[c]), 1.0 if side in (WEST, SOUTH) else -1.0))
    a, b = [], []
    for j in range(ny):
        for i in range(1, nx):
            l, r = j * nx + i - 1, j * nx + i
            if has[l] and has[r] and j * (nx + 1) + i not in on_breach:
                a.append(index[l])
                b.append(index[r])
    for j in range(1, ny):
        for i in range(nx):
            l, r = (j - 1) * nx + i, j * nx + i
            if has[l] and has[r] and (nx + 1) * ny + j * nx + i not in on_breach:
                a.append(index[l])
                b.append(index[r])
    bk = np.array(bank, dtype=float).reshape(-1, 3)
    return Layout(cells, np.array(a, dtype=int), np.array(b, dtype=int), bk[:, 0].astype(int), bk[:, 1].astype(int),
                  bk[:, 2])


def water_cells(points: list, dx: float, reach: float | None = None) -> tuple:
    """A grid over mapped water: (nx, ny, lon0, lat0, wet), a cell wet if a
    water point lies within `reach` m of its centre (1.2 dx by default; 0:
    only the cell a point lies in, for points that tile the water, such as
    binned soundings), and any dry cell enclosed by wet ones filled in."""
    reach = 1.2 * dx if reach is None else reach
    lons, lats = [p[0] for p in points], [p[1] for p in points]
    lon0, lat0 = min(lons) - 2 * dx / KX, min(lats) - 2 * dx / KY
    nx = int(math.ceil((max(lons) - lon0) * KX / dx)) + 2
    ny = int(math.ceil((max(lats) - lat0) * KY / dx)) + 2
    wet = [False] * (nx * ny)
    r = int(math.ceil(reach / dx))
    for lon, lat in points:
        ci, cj = int((lon - lon0) * KX / dx), int((lat - lat0) * KY / dx)
        if reach == 0:
            wet[cj * nx + ci] = True
            continue
        for j in range(max(0, cj - r), min(ny, cj + r + 1)):
            for i in range(max(0, ci - r), min(nx, ci + r + 1)):
                x, y = (i + 0.5) * dx / KX + lon0, (j + 0.5) * dx / KY + lat0
                if math.hypot((x - lon) * KX, (y - lat) * KY) <= reach:
                    wet[j * nx + i] = True
    # Fill enclosed gaps: dry cells not reachable from the grid's edge through dry cells.
    outside = [False] * (nx * ny)
    stack = [j * nx + i for j in range(ny) for i in range(nx) if (i in (0, nx - 1) or j in (0, ny - 1)) and not wet[j * nx + i]]
    for c in stack:
        outside[c] = True
    while stack:
        c = stack.pop()
        i, j = c % nx, c // nx
        for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
            if 0 <= a < nx and 0 <= b < ny:
                k = b * nx + a
                if not wet[k] and not outside[k]:
                    outside[k] = True
                    stack.append(k)
    wet = [w or not o for w, o in zip(wet, outside)]
    return nx, ny, lon0, lat0, wet


def shore_distance(nx: int, ny: int, wet: list) -> list:
    """Each wet cell's distance from the nearest dry cell or the grid's edge, in cells."""
    inf = 10**9
    d = [0 if not w else inf for w in wet]
    frontier = [c for c, w in enumerate(wet) if not w]
    for c, w in enumerate(wet):
        i, j = c % nx, c // nx
        if w and (i in (0, nx - 1) or j in (0, ny - 1)):
            d[c] = 1
            frontier.append(c)
    while frontier:
        nxt = []
        for c in frontier:
            i, j = c % nx, c // nx
            for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                if 0 <= a < nx and 0 <= b < ny:
                    k = b * nx + a
                    if d[k] > d[c] + 1:
                        d[k] = d[c] + 1
                        nxt.append(k)
        frontier = nxt
    return d


def beds_from_hypsometry(nx: int, ny: int, dx: float, wet: list, levels: list, areas: list) -> list:
    """Beds laying out a basin's area against level: the wet cells, farthest
    from shore first, take the levels at which the basin's area reaches
    their running total. Volume and area at every level are the table's (to
    a cell); only where the depth lies is assumed."""
    dist = shore_distance(nx, ny, wet)
    order = sorted((c for c, w in enumerate(wet) if w), key=lambda c: -dist[c])
    cell_area = dx * dx
    total = len(order) * cell_area
    scale = total / max(areas)  # the grid's water against the table's largest area
    bed = [float("nan")] * (nx * ny)
    for n, c in enumerate(order):
        target = (n + 0.5) * cell_area / scale
        # the lowest level at which the table's area reaches the target
        z = levels[-1]
        for k in range(1, len(levels)):
            if areas[k] >= target:
                a0, a1 = areas[k - 1], areas[k]
                f = 0.0 if a1 == a0 else (target - a0) / (a1 - a0)
                z = levels[k - 1] + f * (levels[k] - levels[k - 1])
                break
        bed[c] = z
    return bed


def beds_from_soundings(nx: int, ny: int, dx: float, lon0: float, lat0: float, wet: list, bins: list) -> tuple:
    """Beds from measured soundings binned as (lon, lat, bed m, count): each
    wet cell the soundings-weighted mean of the bins whose centres lie in
    it; a wet cell with none takes its nearest sounded cell's. Returns the
    beds and how many cells were filled so."""
    total, weight = [0.0] * (nx * ny), [0] * (nx * ny)
    for lon, lat, z, n in bins:
        i, j = int((lon - lon0) * KX / dx), int((lat - lat0) * KY / dx)
        if 0 <= i < nx and 0 <= j < ny and wet[j * nx + i]:
            total[j * nx + i] += z * n
            weight[j * nx + i] += n
    bed = [total[c] / weight[c] if weight[c] else float("nan") for c in range(nx * ny)]
    sounded = [c for c in range(nx * ny) if weight[c]]
    if not sounded:
        raise ValueError("no soundings fall in the basin's water")
    filled = 0
    for c, w in enumerate(wet):
        if w and not weight[c]:
            i, j = c % nx, c // nx
            near = min(sounded, key=lambda s: (s % nx - i) ** 2 + (s // nx - j) ** 2)
            bed[c] = bed[near]
            filled += 1
    return bed, filled


def surveyed_areas(bins: list, bin_m: float, steps: int = 32) -> list:
    """A basin's area against level from binned soundings (lon, lat, bed m,
    count): (level m, area m²) from its deepest bin, where the area is 0, up
    to its shallowest, where it is all the bins. Between, the levels at which
    the area reaches each of `steps` equal shares of the whole, and finer
    shares at the bottom (a basin's deepest water is a few scour holes, far
    below the rest), so that a line between rows follows the bed closely in
    few rows."""
    beds = sorted(b[2] for b in bins)
    n, cell = len(beds), bin_m * bin_m
    rows = [(beds[0], 0.0)]
    shares = [1 / (8 * steps), 1 / (4 * steps), 1 / (2 * steps)] + [k / steps for k in range(1, steps + 1)]
    for share in shares:
        i = max(1, min(n, round(share * n)))
        z = beds[i - 1]
        if z > rows[-1][0]:
            rows.append((z, sum(1 for b in beds if b <= z) * cell))
    return rows


def load_surveys(folder: Path, names=None) -> dict:
    """Each surveyed basin's area against level (`surveyed_areas`), by name,
    from a folder of binned surveys (NAME.json, tools/validation/solver/bathymetry.py)."""
    out = {}
    for f in sorted(Path(folder).glob("*.json")):
        if names is None or f.stem in names:
            d = json.loads(f.read_text(encoding="utf-8"))
            out[f.stem] = surveyed_areas(d["bins"], d["bin_m"])
    return out


def breaches(nx: int, ny: int, dx: float, lon0: float, lat0: float, wet: list, openings: list) -> list:
    """A breach per opening (node, lon, lat, width m): the wet cells on the
    basin's edge nearest the opening's node, as many as its width takes,
    each opening on the side facing out toward the node."""
    edge = []
    for c, w in enumerate(wet):
        if not w:
            continue
        i, j = c % nx, c // nx
        for side, (a, b) in ((WEST, (i - 1, j)), (EAST, (i + 1, j)), (SOUTH, (i, j - 1)), (NORTH, (i, j + 1))):
            if not (0 <= a < nx and 0 <= b < ny) or not wet[b * nx + a]:
                edge.append((c, side))
    out, used = [], set()
    for node, lon, lat, width in openings:
        def dist(face):
            c, side = face
            i, j = c % nx, c // nx
            fx = (i + 0.5 + {WEST: -0.5, EAST: 0.5}.get(side, 0.0)) * dx
            fy = (j + 0.5 + {SOUTH: -0.5, NORTH: 0.5}.get(side, 0.0)) * dx
            return math.hypot(fx - (lon - lon0) * KX, fy - (lat - lat0) * KY)
        n = max(1, round(width / dx))
        faces = [f for f in sorted(edge, key=dist) if f not in used][:n]
        used.update(faces)
        out.append((node, faces))
    return out


def cover_from_bins(nx: int, ny: int, dx: float, lon0: float, lat0: float, wet: list, bins: list) -> tuple:
    """Each cell's cover from a mapped cover binned as (lon, lat, cover,
    pixels): the pixel-weighted mean of the bins whose centres lie in the
    cell, 0 on land. Returns the covers and how many wet cells no bin reached
    (they take none)."""
    total, weight = [0.0] * (nx * ny), [0] * (nx * ny)
    for lon, lat, c, n in bins:
        i, j = int((lon - lon0) * KX / dx), int((lat - lat0) * KY / dx)
        if 0 <= i < nx and 0 <= j < ny and wet[j * nx + i]:
            total[j * nx + i] += c * n
            weight[j * nx + i] += n
    cover = [total[c] / weight[c] if weight[c] else 0.0 for c in range(nx * ny)]
    unmapped = sum(1 for c, w in enumerate(wet) if w and not weight[c])
    return cover, unmapped


def wind_series(times, speed, direction, t0: int, dt: float, steps: int) -> tuple:
    """The wind east and north (m/s) for each of `steps` steps of `dt` s from
    `t0`, from a station's readings: speed (m/s) and the direction it blows
    from (degrees clockwise from true north, as stations report), paired by
    time. The readings are averaged as vectors over each hour, and each
    step takes the hourly means at its middle, linearly between hours (an
    hour without readings is bridged so). Returns (east, north, hours with
    readings, hours in the run)."""
    t = np.asarray(times, dtype=float)
    a = np.radians(np.asarray(direction, dtype=float))
    w = np.asarray(speed, dtype=float)
    east, north = -w * np.sin(a), -w * np.cos(a)  # blowing from the north is a wind toward the south
    hour = np.floor(t / 3600.0)
    hours, at = np.unique(hour, return_inverse=True)
    n = np.bincount(at)
    he, hn = np.bincount(at, east) / n, np.bincount(at, north) / n
    mid = (hours + 0.5) * 3600.0
    ts = t0 + (np.arange(steps) + 0.5) * dt
    span = np.unique(np.floor(ts / 3600.0))
    covered = int(np.isin(span, hours).sum())
    return np.interp(ts, mid, he).tolist(), np.interp(ts, mid, hn).tolist(), covered, len(span)


# The ground beside the water (#125, #164): land a level over its bank floods.


@dataclass
class Ground:
    """Ground elevations, m, on a longitude and latitude grid: rows from north
    to south, cell centres at west + (c + 0.5) dlon, north - (r + 0.5) dlat
    (as fdmr_adapters.usgs3dep.grid gives them). For a block, its cells are
    square on the ground: dlon kx = dlat KY (`square_cells`), with kx the
    metres in a degree of longitude at the ground's middle latitude."""

    z: np.ndarray
    west: float
    north: float
    dlon: float
    dlat: float

    def centres(self) -> tuple:
        rows, cols = self.z.shape
        lon = self.west + (np.arange(cols) + 0.5) * self.dlon
        lat = self.north - (np.arange(rows) + 0.5) * self.dlat
        return np.meshgrid(lon, lat)

    @property
    def kx(self) -> float:
        """Metres in a degree of longitude at the ground's middle latitude."""
        return metres_per_lon(self.north - self.z.shape[0] * self.dlat / 2)


def metres_per_lon(lat: float) -> float:
    """Metres in a degree of longitude at a latitude (a sphere's, as KY is)."""
    return KY * math.cos(math.radians(lat))


def square_cells(lat_cell_deg: float, lat: float | None = None) -> tuple:
    """A ground grid's (dlon, dlat) whose cells are square on the ground at
    latitude `lat` (without one, at 38 N: KX)."""
    kx = KX if lat is None else metres_per_lon(lat)
    return lat_cell_deg * KY / kx, lat_cell_deg


def _line_xy(line: list, kx: float = KX) -> np.ndarray:
    return np.array([(lon * kx, lat * KY) for lon, lat in line], dtype=float)


def _distance_and_along(x: np.ndarray, y: np.ndarray, line: list, kx: float = KX) -> tuple:
    """Each point's distance to a polyline, m, and how far along the line its
    nearest point lies, as a share of the line's length."""
    p = _line_xy(line, kx)
    if len(p) == 1:
        p = np.vstack([p, p])
    seg = np.diff(p, axis=0)
    lens = np.hypot(seg[:, 0], seg[:, 1])
    start = np.concatenate([[0.0], np.cumsum(lens)])
    total = max(start[-1], 1e-9)
    best = np.full(np.shape(x), np.inf)
    along = np.zeros(np.shape(x))
    for k, ((ax, ay), (sx, sy), ln) in enumerate(zip(p[:-1], seg, lens)):
        f = np.zeros(np.shape(x)) if ln == 0 else np.clip(((x - ax) * sx + (y - ay) * sy) / (ln * ln), 0.0, 1.0)
        d = np.hypot(ax + f * sx - x, ay + f * sy - y)
        closer = d < best
        best = np.where(closer, d, best)
        along = np.where(closer, (start[k] + f * ln) / total, along)
    return best, along


def river_cells(ground: Ground, channels: list, width: float | None = None) -> np.ndarray:
    """The ground cells that are river: within each channel's half-width of
    its line, or within `width` m of it if given (the line itself: a ground
    cell's width). `channels`: dicts with `line` [(lon, lat)] and `half_width` m."""
    kx = ground.kx
    lon, lat = ground.centres()
    x, y = lon * kx, lat * KY
    out = np.zeros(ground.z.shape, dtype=bool)
    for ch in channels:
        p = _line_xy(ch["line"], kx)
        half = ch["half_width"] if width is None else width
        pad = half + 50.0
        sel = (x >= p[:, 0].min() - pad) & (x <= p[:, 0].max() + pad) & (y >= p[:, 1].min() - pad) & (y <= p[:, 1].max() + pad)
        if not sel.any():
            continue
        d, _ = _distance_and_along(x[sel], y[sel], ch["line"], kx)
        out[sel] |= d <= half
    return out


def water_mask(ground: Ground, polygons: list) -> np.ndarray:
    """The ground cells whose centres lie in mapped water: `polygons`, each a
    list of rings of (lon, lat), the first its outline and the rest its holes
    (a point inside an odd number of a polygon's rings is in it)."""
    rows, cols = ground.z.shape
    lat = ground.north - (np.arange(rows) + 0.5) * ground.dlat
    out = np.zeros((rows, cols), dtype=bool)
    for rings in polygons:
        inside = np.zeros((rows, cols), dtype=bool)
        lo, hi = min(min(p[1] for p in r) for r in rings), max(max(p[1] for p in r) for r in rings)
        sel = np.where((lat >= lo) & (lat <= hi))[0]
        for ring in rings:
            a = np.asarray(ring, dtype=float)
            if len(a) < 3:
                continue
            x0, y0, x1, y1 = a[:-1, 0], a[:-1, 1], a[1:, 0], a[1:, 1]
            if not np.allclose(a[0], a[-1]):  # an open ring is closed
                x0, y0 = np.append(x0, a[-1, 0]), np.append(y0, a[-1, 1])
                x1, y1 = np.append(x1, a[0, 0]), np.append(y1, a[0, 1])
            for r in sel:
                yy = lat[r]
                cross = (y0 > yy) != (y1 > yy)
                if not cross.any():
                    continue
                xs = np.sort(x0[cross] + (yy - y0[cross]) * (x1[cross] - x0[cross]) / (y1[cross] - y0[cross]))
                # Between the 1st and 2nd crossing, the 3rd and 4th, ...: inside this ring.
                c = (xs - ground.west) / ground.dlon - 0.5
                for a_, b_ in zip(c[0::2], c[1::2]):
                    i0, i1 = max(int(np.ceil(a_)), 0), min(int(np.floor(b_)), cols - 1)
                    if i1 >= i0:
                        inside[r, i0:i1 + 1] ^= True
        out |= inside
    return out


def network_water(ground: Ground, mapped: np.ndarray, channels: list, near_m: float = ON_LINE_M) -> np.ndarray:
    """The mapped water that is the network's: each joined piece of
    `mapped` (cells touching side or corner) with a cell within `near_m` of a
    channel's line. A ditch inside a tract, cut off from the river by its
    levee, is not; the river's water is, wherever the schematic line lies."""
    from scipy.ndimage import label

    lab, n = label(mapped, structure=np.ones((3, 3), dtype=bool))
    if n == 0:
        return mapped.copy()
    near = river_cells(ground, channels, width=near_m)
    keep = np.unique(lab[near & mapped])
    return np.isin(lab, keep[keep > 0])


def area_from_seed(ground: Ground, river: np.ndarray, seed: tuple, top: float) -> np.ndarray:
    """The ground joined to the seed (lon, lat) through cells lower than
    `top` m that are not river: one area enclosed by its banks and the
    higher ground round it."""
    from scipy.ndimage import label

    low = np.isfinite(ground.z) & (ground.z < top) & ~river
    lab, _ = label(low)
    r = int((ground.north - seed[1]) / ground.dlat)
    c = int((seed[0] - ground.west) / ground.dlon)
    if not (0 <= r < lab.shape[0] and 0 <= c < lab.shape[1]) or lab[r, c] == 0:
        what = "is on the network's mapped water" if (0 <= r < lab.shape[0] and 0 <= c < lab.shape[1]) and river[r, c] else \
            f"is not on ground below {top} m"
        raise ValueError(f"the seed {seed} {what}")
    area = lab == lab[r, c]
    if area[0, :].any() or area[-1, :].any() or area[:, 0].any() or area[:, -1].any():
        raise ValueError(f"the ground below {top} m from {seed} runs off the ground grid: no bank encloses it")
    return area


def _strips(side: int, i: int, j: int, m: int, n: int) -> list:
    """The ground cells outward from a block cell's side, a row (or column)
    at a time, from the middle of the cell, `n` steps."""
    rows, cols = range(j * m, (j + 1) * m), range(i * m, (i + 1) * m)
    if side == WEST:
        return [[(r, i * m + m // 2 - 1 - k) for r in rows] for k in range(n)]
    if side == EAST:
        return [[(r, i * m + (m + 1) // 2 + k) for r in rows] for k in range(n)]
    if side == SOUTH:
        return [[(j * m + m // 2 - 1 - k, c) for c in cols] for k in range(n)]
    return [[(j * m + (m + 1) // 2 + k, c) for c in cols] for k in range(n)]


def ground_block(ground: Ground, area: np.ndarray, channels: list, dx: float, manning: float,
                 reach_m: float = 300.0, share: float = 0.5, name: str = "", water: np.ndarray | None = None) -> Block:
    """A flooded-area block for one area of ground (`area_from_seed`), on
    square cells of about `dx` m (whole numbers of ground cells):

    - its cells: those whose ground cells are at least `share` the area's;
      each cell's bed is the mean of its area's ground;
    - its banks: each edge face of the block from which, looking out, the
      network's water lies within `reach_m`. The highest ground passed on the
      way is the face's crest (where the area's own ground runs to the water,
      as at a levee lowered to a weir, it is that ground); its node is the
      nearer end of the channel nearest that water. An edge face with no
      water within reach is closed (higher ground, or another area beyond a
      levee). The water is:
      - with `water` (#164), the network's mapped water (`network_water`):
        a step of the walk mostly on it. The crest is then the lowest way
        across: of the lines of ground cells reaching that water (followed
        INTO_WATER_M into it), the lowest of each line's highest ground (a
        breach narrower than the face is taken as the face's width);
      - without it (#125), found on the ground: a step mostly of ground
        outside the area lying DROP_M or more below the bank passed, with a
        channel's line within NEAR_M (which takes a tract's own low ground
        for water where a schematic line lies over it);
    - Manning's n, one value over the ground.

    `channels`: dicts with `line`, `half_width` (m), `up` and `down` nodes."""
    kx = ground.kx
    if abs(ground.dlon * kx - ground.dlat * KY) > 0.01 * ground.dlat * KY:
        raise ValueError("the ground's cells are not square at its latitude (square_cells)")
    m = max(1, round(dx / (ground.dlat * KY)))
    dx_m = m * ground.dlat * KY
    zs, ar = ground.z[::-1], area[::-1]  # rows from south to north
    wet = None if water is None else water[::-1]
    ny, nx = zs.shape[0] // m, zs.shape[1] // m
    south = ground.north - zs.shape[0] * ground.dlat
    cells_in = np.zeros((ny, nx), dtype=bool)
    bed = [float("nan")] * (nx * ny)
    for j in range(ny):
        for i in range(nx):
            a = ar[j * m:(j + 1) * m, i * m:(i + 1) * m]
            if a.mean() >= share:
                cells_in[j, i] = True
                bed[j * nx + i] = float(np.nanmean(zs[j * m:(j + 1) * m, i * m:(i + 1) * m][a]))
    if not cells_in.any():
        raise ValueError("no block cell is mostly the area's ground")
    lon, lat = ground.centres()
    lon, lat = lon[::-1], lat[::-1]
    reach = max(1, int(round(reach_m / (ground.dlat * KY))))
    into_steps = max(1, int(round(INTO_WATER_M / (ground.dlat * KY))))
    nearest: dict = {}
    boxes = [(_line_xy(ch["line"], kx), ch) for ch in channels]
    boxes = [(p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max(), ch) for p, ch in boxes]

    def channel_at(r: int, c: int) -> tuple:
        """How far a ground cell lies from the water of the nearest channel
        (its distance to the line less its half-width, m), and that channel's
        nearer end node."""
        if (r, c) not in nearest:
            x, y = np.array([lon[r, c] * kx]), np.array([lat[r, c] * KY])
            best = (np.inf, None)
            for x0, x1, y0, y1, ch in boxes:
                # A channel whose box lies farther than the best found cannot be nearer.
                if max(x0 - x[0], x[0] - x1, y0 - y[0], y[0] - y1, 0.0) - ch["half_width"] >= best[0]:
                    continue
                d, f = _distance_and_along(x, y, ch["line"], kx)
                gap = max(0.0, d[0] - ch["half_width"])
                if gap < best[0]:
                    best = (gap, ch["up"] if f[0] < 0.5 else ch["down"])
            nearest[(r, c)] = best
        return nearest[(r, c)]

    faces_by_node: dict = {}
    opened = closed = 0
    rows_all, cols_all = zs.shape
    for j in range(ny):
        for i in range(nx):
            if not cells_in[j, i]:
                continue
            for side, (di, dj) in ((WEST, (-1, 0)), (EAST, (1, 0)), (SOUTH, (0, -1)), (NORTH, (0, 1))):
                a, b = i + di, j + dj
                if 0 <= a < nx and 0 <= b < ny and cells_in[b, a]:
                    continue
                # Walk out a step (a row or column of the strip) at a time.
                crest, bank, hit, into = -np.inf, -np.inf, None, None
                path_top = np.full(m, -np.inf)  # with mapped water: the highest ground on each line of cells so far
                for strip in _strips(side, i, j, m, reach + m + into_steps):
                    inside = [(0 <= r < rows_all and 0 <= c < cols_all) for r, c in strip]
                    strip_all, strip = strip, [rc for rc, ok in zip(strip, inside) if ok]
                    zz = [zs[r, c] for r, c in strip if np.isfinite(zs[r, c])]
                    if not zz:
                        break
                    if wet is not None:
                        # The crest is the lowest way across the bank (#164): of the lines of
                        # ground cells from the area's own ground to the water, the lowest of
                        # each one's highest ground. A gap narrower than the face, such as a breach, is so taken
                        # as the face's own width; a bank on a slant is crossed by each line.
                        # Each line is followed INTO_WATER_M into the water, since a mapped
                        # outline can cover a levee's water side or its crest.
                        for k, ((r, c), ok) in enumerate(zip(strip_all, inside)):
                            if path_top[k] == -np.inf and not (ok and ar[r, c] and np.isfinite(zs[r, c])):
                                path_top[k] = np.nan  # a line not starting on the area's own ground is not one of its ways out
                            elif ok and np.isfinite(zs[r, c]):
                                path_top[k] = max(path_top[k], zs[r, c])
                        on = [(r, c) for r, c in strip if wet[r, c] and not ar[r, c]]
                        if into is None and 2 * len(on) > len(strip):
                            into, hit = into_steps, on[len(on) // 2]
                        if into is not None:
                            into -= 1
                            if into < 0:
                                reached = [k for k, ((r, c), ok) in enumerate(zip(strip_all, inside))
                                           if ok and wet[r, c] and np.isfinite(path_top[k]) and path_top[k] > -np.inf]
                                if reached:
                                    crest = float(min(path_top[k] for k in reached))
                                else:
                                    hit = None
                                break
                        continue
                    else:
                        # Water on the ground (#125): judged against the bank as most of each step
                        # stands (its 80th percentile), so a few high cells do not make the area's own
                        # ground beyond them look like water. A ditch in the area is the area's; low
                        # ground beyond a levee with no channel near is walked over.
                        low = [(r, c) for r, c in strip if not ar[r, c] and np.isfinite(zs[r, c]) and zs[r, c] <= bank - DROP_M]
                        if 2 * len(low) > len(strip):
                            here = low[len(low) // 2]
                            if channel_at(*here)[0] <= NEAR_M:
                                hit = here
                                break
                    crest = max(crest, max(zz))
                    bank = max(bank, float(np.percentile(zz, 80)))
                if hit is None or not np.isfinite(crest):
                    closed += 1
                    continue
                faces_by_node.setdefault(channel_at(*hit)[1], []).append(((j * nx + i, side), round(float(crest), 3)))
                opened += 1
    found = [(node, [f for f, _ in fs], [c for _, c in fs]) for node, fs in sorted(faces_by_node.items())]
    crests = [c for _, _, cs in found for c in cs]
    label = f"{name}: " if name else ""
    to_water = "the network's mapped water" if wet is not None else "the river"
    rule = "the lowest way over the ground from each face to" if wet is not None else "the highest ground between each face and"
    banks = (f"{label}{opened} faces on banks to {len(found)} nodes, crests {min(crests):.2f} to {max(crests):.2f} m, "
             f"{rule} {to_water}; {closed} edge faces closed") if crests else \
        f"{label}no bank faces {to_water} within {reach_m:.0f} m"
    assumptions = [
        f"{label}{int(cells_in.sum())} cells of {dx_m:.0f} m, each bed the mean of its ground",
        banks,
        f"{label}each bank face takes its nearest node's level: the level along a channel between its nodes is not drawn",
        f"{label}Manning's n {manning} over the whole ground",
    ]
    return Block(nx, ny, dx_m, bed, [manning] * (nx * ny), found, ground.west, south, assumptions)
