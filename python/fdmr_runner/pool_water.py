"""Where each pool's water is (a flooded island, a forebay, a marina's
lagoons), as points spread evenly over it, so the map draws what is in a pool
on its water rather than on a disc that crosses its banks.

A pool (DSM2's reservoir) has a volume and a level but no shape. Its shape
comes from a named map source in the region's DSM2 config (`[pool_water]`):
OpenStreetMap elements (`osm`, under the Open Database Licence), the NHD
waterbody holding a point (`nhd_at`, public domain), or the cells of a
region file that measured it (`cells`: a survey's sounded bins, from
tools/validation/solver/bathymetry.py, or a ground block's cells at or below
`below_m`, from fdmr_runner.ground_build), outlined by `cells_outline`. Each is chosen by hand
from what the maps hold there, and its area is checked against DSM2's. Points
lie on a regular grid over the outline (inside: an odd number of edge
crossings), about one per POINT_SPACING_M, at most MAX_POINTS, thinned
evenly. Pools with no mapped outline of their own keep the disc.

Water polygons retain separate shores and islands. Assemble them from
unsimplified edges with the optional 'shorelines' dependencies. The old
Douglas and Peucker simplifier (ref:douglas1973) remains available to
verify historical files but cannot establish polygon topology.

Run once, and again when a source changes:
    python -m fdmr_runner.pool_water ../regions/sf-bay-delta
It writes regions/<id>/pool_water.json, which the Delta's publish reads.
"""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
import json
import math
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import fdmr_geo
from fdmr_adapters import nhd, osm

POINT_SPACING_M = 60.0  # one point per 60 m x 60 m: dots on water, never more than the eye resolves
MAX_POINTS = 1500  # per pool: plenty for the particles a pool holds (8 per km2, worker.ts)
M_PER_DEG = fdmr_geo.M_PER_DEG  # m per degree of latitude (fdmr_geo)
OUTLINE_TOLERANCE_M = 15.0  # an outline's simplified line keeps within this of the source's


def simplify(ring: list, tolerance_m: float = OUTLINE_TOLERANCE_M) -> list:
    """A ring of (lon, lat) thinned by Douglas and Peucker's method: every
    dropped point lies within `tolerance_m` of the line kept."""
    if len(ring) < 4:
        return [list(p) for p in ring]
    lat0 = sum(p[1] for p in ring) / len(ring)
    kx = M_PER_DEG * math.cos(math.radians(lat0))
    xy = [((p[0]) * kx, p[1] * M_PER_DEG) for p in ring]
    keep = [False] * len(ring)
    keep[0] = keep[-1] = True
    stack = [(0, len(ring) - 1)]
    while stack:
        a, b = stack.pop()
        (ax, ay), (bx, by) = xy[a], xy[b]
        dx, dy = bx - ax, by - ay
        norm = math.hypot(dx, dy)
        best, k = -1.0, -1
        for i in range(a + 1, b):
            px, py = xy[i]
            d = abs(dy * (px - ax) - dx * (py - ay)) / norm if norm > 0 else math.hypot(px - ax, py - ay)
            if d > best:
                best, k = d, i
        if best > tolerance_m:
            keep[k] = True
            stack += [(a, k), (k, b)]
    return [[round(p[0], 5), round(p[1], 5)] for p, kept in zip(ring, keep) if kept]


def inside(x: float, y: float, edges: list[list[tuple[float, float]]]) -> bool:
    """Whether (x, y) is inside the area the edges bound: a ray east from it
    crosses them an odd number of times (rings or loose pieces of them)."""
    n = 0
    for line in edges:
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
                n += 1
    return n % 2 == 1


def points(edges: list[list[tuple[float, float]]], spacing_m: float = POINT_SPACING_M,
           max_points: int = MAX_POINTS) -> tuple[list[tuple[float, float]], float]:
    """Points on a regular grid inside the outline, and the outline's area, m2
    (grid cells inside times a cell's area)."""
    xs = [x for ln in edges for x, _ in ln]
    ys = [y for ln in edges for _, y in ln]
    lat0 = (min(ys) + max(ys)) / 2
    dy = spacing_m / M_PER_DEG
    dx = dy / math.cos(math.radians(lat0))
    pts = []
    y = min(ys) + dy / 2
    while y < max(ys):
        x = min(xs) + dx / 2
        while x < max(xs):
            if inside(x, y, edges):
                pts.append((round(x, 5), round(y, 5)))
            x += dx
        y += dy
    area = len(pts) * spacing_m**2
    if len(pts) > max_points:
        step = len(pts) / max_points
        pts = [pts[int(i * step)] for i in range(max_points)]
    return pts, area


def cells_outline(centres: list[tuple[float, float]], size_m: float, fine: int = 5,
                  close: int = 0) -> list[list[tuple[float, float]]]:
    """The outline of the water a set of square cells covers (each `size_m`
    across, about its centre, as lon, lat): rings of (lon, lat) along the
    edge of a raster `fine` times finer than the cells, the water on each
    ring's left. Holes (land inside) are rings of their own. `close`: gaps
    up to twice this many raster cells wide are filled first (grown, then
    shrunk back; a morphological closing), for cells whose centres are not
    on a regular grid, such as a survey's bins at their soundings' mean."""
    if not centres:
        return []
    lat0 = sum(c[1] for c in centres) / len(centres)
    kx = M_PER_DEG * math.cos(math.radians(lat0))
    r = size_m / fine
    lon0, lat_0 = min(c[0] for c in centres), min(c[1] for c in centres)
    wet = set()
    for lon, lat in centres:
        x, y = (lon - lon0) * kx / r, (lat - lat_0) * M_PER_DEG / r
        i0, j0 = math.floor(x - fine / 2 + 1e-6), math.floor(y - fine / 2 + 1e-6)  # exactly `fine` raster cells a side
        for i in range(i0, i0 + fine):
            for j in range(j0, j0 + fine):
                wet.add((i, j))
    ring_k = [(a, b) for a in range(-close, close + 1) for b in range(-close, close + 1)]
    if close:
        grown = {(i + a, j + b) for i, j in wet for a, b in ring_k}
        wet = {(i, j) for i, j in grown if all((i + a, j + b) in grown for a, b in ring_k)}
    nxt: dict = {}
    for i, j in wet:
        for nb, a, b in (((i, j - 1), (i, j), (i + 1, j)), ((i + 1, j), (i + 1, j), (i + 1, j + 1)),
                         ((i, j + 1), (i + 1, j + 1), (i, j + 1)), ((i - 1, j), (i, j + 1), (i, j))):
            if nb not in wet:
                nxt.setdefault(a, []).append(b)
    rings = []
    while nxt:
        start = next(iter(nxt))
        ring, v = [start], start
        while True:
            w = nxt[v].pop()
            if not nxt[v]:
                del nxt[v]
            ring.append(w)
            v = w
            if v == start or v not in nxt:
                break
        rings.append([(round(lon0 + i * r / kx, 6), round(lat_0 + j * r / M_PER_DEG, 6)) for i, j in ring])
    return rings


def cells_of(region_dir: Path, src: dict) -> tuple[list, float, int, str]:
    """A `cells` source's centres, cell size (m), the closing its outline
    takes (`cells_outline`: a survey's bins lie at their soundings' mean,
    within half a bin of their grid; a ground block's cells on it) and
    what they are."""
    d = json.loads((region_dir / src["cells"]).read_text(encoding="utf-8"))
    if "bins" in d:  # a survey's soundings, binned (tools/validation/solver/bathymetry.py)
        return ([(b[0], b[1]) for b in d["bins"]], float(d["bin_m"]), 3,
                f"{d.get('source', src['cells'])}, its sounded {d['bin_m']:g} m bins (ref:{d['reference']})")
    from fdmr_plugins.flooded import KX as kx, KY as lat_k  # the block's own cells (fdmr_plugins.flooded)

    below = float(src.get("below_m", math.inf))
    out = [(d["lon0"] + (c % d["nx"] + 0.5) * d["dx"] / kx, d["lat0"] + (c // d["nx"] + 0.5) * d["dx"] / lat_k)
           for c, b in enumerate(d["bed"]) if b is not None and b <= below]
    return out, float(d["dx"]), 0, (f"{src['cells']}: its {d['dx']:.0f} m cells of 3DEP ground (ref:usgs3dep_image)"
                                 + (f" at or below {below:g} m NAVD88" if below < math.inf else ""))


def terrain_outline(region_dir: Path, src: dict) -> list | None:
    """Use exact terrain pixel edges only when its declared source grid matches."""
    from fdmr_plugins.flooded import KX, KY, ground

    path = Path(src["cells"])
    if path.parent != Path("ground") or not (region_dir / "ground.toml").is_file():
        return None
    data = json.loads((region_dir / path).read_bytes())
    if "bins" in data or not all(
        key in data
        for key in (
            "lon0",
            "lat0",
            "nx",
            "ny",
            "dx",
            "bed",
            "manning",
            "breaches",
            "assumptions",
        )
    ):
        return None
    block = ground.read_block(region_dir / path)
    kx = ground.raster_longitude_m(region_dir, path.stem, block)
    if kx == KX:
        return None
    # Use shared integer grid lines so adjacent cells have identical corners.
    # The original raster's angular spacing survives any discarded edge rows.
    import shapely as sh

    limit = float(src.get("below_m", math.inf))
    xs = [block.lon0 + i * block.dx / kx for i in range(block.nx + 1)]
    ys = [block.lat0 + j * block.dx / KY for j in range(block.ny + 1)]
    cells = []
    for cell, z in enumerate(data["bed"]):
        if z is not None and z <= limit:
            j, i = divmod(cell, block.nx)
            cells.append(sh.box(xs[i], ys[j], xs[i + 1], ys[j + 1]))
    merged = sh.coverage_union_all(cells)
    return [list(r.coords) for r in sh.get_rings(sh.get_parts(merged))]


def polygons(edges: list) -> list:
    """Make GeoJSON MultiPolygon coordinates from the *same* edges as points.

    Member ways can run in either direction. Node their intersections, then
    keep only bounded faces whose interior passes the particle parity test.
    This handles shared banks, holes and separate basins without bridging
    unmatched ends. Shapely is only needed at offline preparation time.
    """
    import shapely as sh
    from shapely.geometry.polygon import orient

    if not edges or any(len(line) < 2 for line in edges):
        raise ValueError("incomplete pool shoreline")
    ends = Counter(tuple(p) for line in edges for p in (line[0], line[-1]))
    if any(n % 2 for n in ends.values()):
        raise ValueError("incomplete pool shoreline")
    lines = sh.node(sh.MultiLineString(edges))
    faces, cuts, dangles, bad = sh.polygonize_full(sh.get_parts(lines))
    if any(not part.is_empty for part in (cuts, dangles, bad)):
        raise ValueError("incomplete pool shoreline")
    water = []
    for face in faces.geoms:
        point = face.representative_point()
        if inside(point.x, point.y, edges):
            water.append(face)
    geom = sh.union_all(water).simplify(0, preserve_topology=True)
    if geom.is_empty or not geom.is_valid:
        raise ValueError("invalid pool shoreline")
    result = []
    for part in sh.get_parts(geom.normalize()):
        poly = orient(part, sign=1.0)
        result.append([[[x, y] for x, y in ring.coords] for ring in (poly.exterior, *poly.interiors)])
    return result


def mapped_pools(region_dir: Path) -> dict:
    """Read current shapes, or a frozen supplement for an exact legacy file.

    Historical studies pin pool_water.json byte for byte. The supplement
    preserves that file. Never apply a stale geometry to a different pool.
    """
    path = region_dir / "pool_water.json"
    if not path.exists():
        return {}
    pools = json.loads(path.read_bytes())["pools"]
    supplement = region_dir / "pool_polygons.json"
    if supplement.exists():
        for key, record in json.loads(supplement.read_bytes()).items():
            data = pools.get(key)
            if data and "polygons" not in data and pool_digest(data) == record["source_sha256"]:
                data["polygons"] = record["polygons"]
    return pools


def pool_digest(data: dict) -> str:
    """Stable across JSON indentation, key order and checkout line endings."""
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build(region_dir: Path, osm_get=osm.query, nhd_get=nhd.get_json, only: list[str] | None = None) -> dict:
    """Every pool's mapped water, or with `only` those pools', the rest kept
    from the region's pool_water.json as it is."""
    cfg = tomllib.loads((region_dir / "dsm2.toml").read_text(encoding="utf-8"))
    out = {"built": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "pools": {}}
    if only:  # the file's date stays the rest's; each pool built now says so
        out = json.loads((region_dir / "pool_water.json").read_text(encoding="utf-8"))
        unknown = set(only) - set(cfg.get("pool_water", {}))
        if unknown:
            raise ValueError(f"not in [pool_water]: {sorted(unknown)}")
    for pool, src in cfg.get("pool_water", {}).items():
        if only and pool not in only:
            continue
        surveyed_area = None
        if "osm" in src:
            edges = osm.outlines(list(src["osm"]), get=osm_get)
            source = f"OpenStreetMap {', '.join(src['osm'])}; {osm.ATTRIBUTION}"
        elif "nhd_at" in src:
            attrs, edges = nhd.waterbody_at(src["nhd_at"]["lon"], src["nhd_at"]["lat"], get=nhd_get)
            source = f"NHD Waterbody - Large Scale {attrs.get('permanent_identifier', '')}; {nhd.ATTRIBUTION}"
        elif "cells" in src:
            centres, size, close, source = cells_of(region_dir, src)
            edges = terrain_outline(region_dir, src)
            if edges is None:
                edges = cells_outline(centres, size, close=close)
            else:
                # Cell area is known. Counting sampled dots only estimates it.
                surveyed_area = len(centres) * size**2
        else:
            raise ValueError(f"[pool_water] {pool}: give osm, nhd_at or cells")
        shapes = polygons(edges)
        pts, area = points(edges)
        if surveyed_area is not None:
            area = surveyed_area
        out["pools"][pool] = {"source": source, "area_m2": round(area), "points": pts, "polygons": shapes,
                              **({"built": datetime.now(timezone.utc).strftime("%Y-%m-%d")} if only else {})}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("--only", nargs="+", help="build these pools only, keeping the rest as the file has them")
    args = ap.parse_args(argv)
    region_dir = Path(args.region)
    out = build(region_dir, only=args.only)
    (region_dir / "pool_water.json").write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8")
    for pool, p in out["pools"].items():
        print(f"{pool}: {len(p['points'])} points over {p['area_m2'] / 1e6:.2f} km2 of mapped water ({p['source'][:60]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
