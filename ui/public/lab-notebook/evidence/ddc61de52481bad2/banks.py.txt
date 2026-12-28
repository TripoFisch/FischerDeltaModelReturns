"""Build Bay–Delta display support offline from archived geometry and regional tiles.

The selection envelope only determines which existing mapped features to keep.
Never buffer water, turn a line into a polygon or infer a channel cross section.
"""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as geo
from fdmr_runner.display_water import validate
from mapbox_vector_tile.decoder import TileData
from pmtiles.reader import MmapSource, Reader

Z = 14
N = 2**Z


def tilespace(points):
    x, y = np.asarray(points).T
    return (
        np.stack(
            [(x + 180) / 360, (1 - np.arcsinh(np.tan(np.radians(y))) / np.pi) / 2],
            axis=1,
        )
        * N
    )


def geographic(points):
    x, y = (points / N).T
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * y))))
    return np.round(np.stack([x * 360 - 180, lat], axis=1), 6)


def coverage(path):
    index = json.loads((path / "index.json").read_bytes())
    assert path.name == "sf-bay-delta"
    zones = []
    reaches = []
    receipts = {}
    for entry in index["reaches"]:
        reach = entry["id"]
        if reach == "canals":  # covered aqueducts are not open rivers
            continue
        raw = (path / f"{reach}.json").read_bytes()
        receipts[reach] = hashlib.sha256(raw).hexdigest()
        d = json.loads(raw)
        reaches.append(reach)
        if "lines" in d:
            for element, line in zip(d["elements"], d["lines"], strict=True):
                radius = max(0.08, element["width_m"] / 3400 + 0.02)
                zones.append(
                    geo.LineString(tilespace(line)).buffer(radius, quad_segs=2)
                )
            for pool in d.get("pools", []):
                if pool.get("points"):
                    zones.append(
                        geo.MultiPoint(tilespace(pool["points"])).convex_hull.buffer(
                            0.1
                        )
                    )
        else:
            points = tilespace(np.stack([d["lon"], d["lat"]], axis=1))
            surface = geo.union_all(geo.polygons(points[np.asarray(d["triangles"])]))
            zones.append(surface.buffer(0.05))
    return reaches, zones, receipts


def parts(shape):
    if shape.is_empty:
        return
    if shape.geom_type in ("LineString", "Polygon"):
        yield shape
    else:
        for child in getattr(shape, "geoms", []):
            yield from parts(child)


def water(raw, x, y):
    tile = TileData(gzip.decompress(raw))
    layers = tile.tile.layers
    for k in reversed(range(len(layers))):
        if layers[k].name != "water":
            del layers[k]
    if not layers:
        return
    extent = layers[0].extent
    tile.default_options = {
        "transformer": lambda i, j: (x + i / extent, y + 1 - j / extent)
    }
    for f in tile.get_message()["water"]["features"]:
        obj = geo.geometry.shape(f["geometry"])
        if "Polygon" in obj.geom_type:
            yield from (
                p for p in parts(geo.make_valid(obj)) if p.geom_type == "Polygon"
            )
        elif "LineString" in obj.geom_type and f["properties"].get("kind") in (
            "river",
            "stream",
            "canal",
            "ditch",
            "drain",
        ):
            yield from parts(obj)


def build(path, archive):
    reaches, zones, receipts = coverage(path)
    tree = geo.STRtree(zones)
    lo, hi = np.floor(geo.total_bounds(zones)).astype(int).reshape(2, 2)
    polygons, lines = [], []
    count = 0
    with archive.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
        reader = Reader(MmapSource(f))
        for x in range(lo[0], hi[0] + 1):
            for y in range(lo[1], hi[1] + 1):
                box = geo.box(x, y, x + 1, y + 1)
                ids = tree.query(box, predicate="intersects")
                if not len(ids):
                    continue
                raw = reader.get(Z, x, y)
                if not raw:
                    raise ValueError(f"Missing basemap tile {Z}/{x}/{y}")
                count += 1
                if count % 1000 == 0:
                    print(count, "tiles checked", flush=True)
                nearby = tree.geometries[ids]
                for g in water(raw, x, y):
                    if not geo.intersects(nearby, g).any():
                        continue
                    for p in parts(g.intersection(box)):
                        # A tile seam through a polygon is never a mapped river.
                        if p.geom_type != g.geom_type:
                            continue
                        item = geo.transform(p, geographic)
                        if item.geom_type == "LineString":
                            lines.append(list(item.coords))
                        elif item.area > 0:
                            for polygon in parts(geo.make_valid(item)):
                                if polygon.geom_type == "Polygon":
                                    polygons.append(
                                        geo.geometry.mapping(polygon)["coordinates"]
                                    )
    bounds = geographic(np.array([[lo[0], hi[1] + 1], [hi[0] + 1, lo[1]]])).flatten()
    data = {
        "schema": 1,
        "scope": "display-only",
        "reaches": reaches,
        "coverage_bbox": bounds.tolist(),
        "provenance": {
            "source": "OpenStreetMap water from regional Protomaps tiles",
            "attribution": "© OpenStreetMap contributors, Protomaps",
            "url": "https://protomaps.com/",
            "sha256": digest,
            "tile_zoom": [Z],
            "tiles": count,
            "geometry_sha256": receipts,
            "method": "Retain intersecting mapped features near published waterways and meshes. "
            "Clip tile buffers, preserve islands, round to six decimals. "
            "Mapped stream lines have no bank width. No canals reach or hydraulic changes.",
        },
        "geojson": {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {},
                    "geometry": {"type": "MultiPolygon", "coordinates": polygons},
                }
            ],
        },
        "waterway_lines": lines,
    }
    encoded = json.dumps(data, separators=(",", ":"), allow_nan=False).encode()
    validate(json.loads(encoded))
    print(count, len(polygons), len(lines), len(encoded), flush=True)
    return encoded


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("geometry", type=Path)
    parser.add_argument("tiles", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_bytes(build(args.geometry, args.tiles))
