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
        return (self.nx, self.ny, self.dx, self.bed, self.manning, self.breaches, wind,
                (self.kind, self.cover, self.vegetation))

    def where(self, c: int) -> tuple:
        """A cell's centre, (lon, lat)."""
        i, j = c % self.nx, c // self.nx
        return (self.lon0 + (i + 0.5) * self.dx / KX, self.lat0 + (j + 0.5) * self.dx / KY)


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
