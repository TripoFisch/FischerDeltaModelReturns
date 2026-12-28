"""Audit model widths against connected mapped water and CDFW shore lines.

One perpendicular probe each quarter, middle and third quarter of an element.
Distances are approximate metres. A static map cannot determine flow area.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import shapely as geo

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions/sf-bay-delta"
XY = np.array([111195 * np.cos(np.radians(38.5)), 111195])


def coordinates(lonlat):
    return lonlat * XY


def parts(g):
    if g.geom_type == "LineString" and g.length > 0:
        yield g
    else:
        for child in getattr(g, "geoms", []):
            yield from parts(child)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("geometry", type=Path)
    args = parser.parse_args()
    data = json.loads((REGION / "display_water.json").read_bytes())
    polygons = data["geojson"]["features"][0]["geometry"]["coordinates"]
    water = geo.STRtree(
        [geo.transform(geo.Polygon(p[0], p[1:]), coordinates) for p in polygons]
    )
    streams = geo.STRtree(
        [geo.LineString(coordinates(np.array(p))) for p in data["waterway_lines"]]
    )
    esi = json.loads((REGION / "shoreline_esi.json").read_bytes())
    shore = geo.STRtree(
        [geo.LineString(coordinates(np.array(r["line"]))) for r in esi["lines"]]
    )
    with (HERE / "sections.csv").open("w", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "reach",
                "element",
                "fraction",
                "lon",
                "lat",
                "nominal_m",
                "support",
                "connected_m",
                "esi_edges_within_25m",
            ]
        )
        for reach, expected in data["provenance"]["geometry_sha256"].items():
            raw = (args.geometry / f"{reach}.json").read_bytes()
            assert hashlib.sha256(raw).hexdigest() == expected
            body = json.loads(raw)
            if body.get("dims") != 1:
                continue
            for i, (e, p) in enumerate(
                zip(body["elements"], body["lines"], strict=True)
            ):
                width = e["width_m"]
                line = geo.LineString(coordinates(np.array(p)))
                for f in (0.25, 0.5, 0.75):
                    point = line.interpolate(f, normalized=True)
                    x, y = np.array(point.coords[0]) / XY
                    desc = [reach, e.get("id", i), f, round(x, 6), round(y, 6), width]
                    if not len(water.query(point, predicate="intersects")):
                        on_line = (
                            len(streams.query(point, predicate="dwithin", distance=2))
                            > 0
                        )
                        writer.writerow([*desc, "line" if on_line else "gap", "", ""])
                        continue
                    mid = f * line.length
                    dx, dy = (
                        np.array(line.interpolate(mid + 0.5).coords[0])
                        - line.interpolate(max(0, mid - 0.5)).coords[0]
                    )
                    if np.hypot(dx, dy) < 1e-6 or width <= 0:
                        writer.writerow([*desc, "degenerate", "", ""])
                        continue
                    normal = np.array([-dy, dx]) / np.hypot(dx, dy)
                    bounds = np.array(point.coords[0]) + np.outer(
                        [-width / 2, width / 2], normal
                    )
                    cross = geo.LineString(bounds)
                    candidates = water.geometries[water.query(cross)]
                    hits = geo.intersection(candidates, cross)
                    intervals = []
                    for hit in hits:
                        for segment in parts(hit):
                            ends = (np.array(segment.coords) - point.coords[0]) @ normal
                            intervals.append((min(ends), max(ends)))
                    # Merge adjacent pieces across tile seams, never across islands.
                    merged = []
                    for a, b in sorted(intervals):
                        if merged and a <= merged[-1][1] + 1e-6:
                            merged[-1][1] = max(merged[-1][1], b)
                        else:
                            merged.append([a, b])
                    a, b = next(
                        ((a, b) for a, b in merged if a <= 1e-6 and b >= -1e-6), (0, 0)
                    )
                    edges = [v for v in (a, b) if abs(v) < width / 2 - 1e-5]
                    matched = sum(
                        bool(
                            len(
                                shore.query(
                                    geo.Point(point.coords[0] + normal * v),
                                    predicate="dwithin",
                                    distance=25,
                                )
                            )
                        )
                        for v in edges
                    )
                    writer.writerow([*desc, "polygon", round(b - a, 2), matched])


if __name__ == "__main__":
    main()
