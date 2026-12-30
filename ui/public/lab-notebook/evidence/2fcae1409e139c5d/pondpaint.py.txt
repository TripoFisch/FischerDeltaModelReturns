"""Inspect the viewer's exterior ring construction geometrically, without rendering."""

import json
import os
from pathlib import Path

import shapely as sh
from pondsites import OUTLINE_TOLERANCE_M, ROOT, UTM, digest


def polys(shape):
    if shape.geom_type == "Polygon":
        return [shape]
    if shape.geom_type in ("MultiPolygon", "GeometryCollection"):
        return [s for poly in shape.geoms for s in polys(poly)]
    return []


def measure(entry):
    # Close each polyline explicitly, even those already ending at their start.
    pieces = [sh.Polygon([*r, r[0]]) for r in entry["outline"]]
    raw = sh.MultiPolygon(pieces)
    areas = [poly for p in pieces for poly in polys(sh.make_valid(p))]
    area = sh.union_all(areas)
    edges = sh.MultiLineString(entry["outline"])
    grid = sh.points(entry["points"])
    wet = sh.covers(area, grid)
    outside = (
        sh.distance(
            sh.transform(edges, UTM, interleaved=False),
            sh.transform(grid, UTM, interleaved=False),
        )
        > OUTLINE_TOLERANCE_M
    )
    metric = sh.transform(area, UTM, interleaved=False)
    return {
        "sample": len(grid),
        "covered": int(wet.sum()),
        "far": int(outside.sum()),
        "far_covered": int((wet & outside).sum()),
        "invalid": sum(not p.is_valid for p in pieces),
        "multi_valid": bool(raw.is_valid),
        "reference_m2": entry["area_m2"],
        "union_m2": metric.area,
        "overlap_m2": sum(sh.transform(p, UTM, interleaved=False).area for p in areas)
        - metric.area,
        "holes_m2": sum(sh.Polygon(h).area for p in polys(metric) for h in p.interiors),
    }


def run():
    path = (
        ROOT.parents[2]
        / "docs/lab-notebook/snapshots/heat216-pondpaint-20261230/regions/sf-bay-delta/pool_water.json"
    )
    result = {
        "geometry": digest(path),
        "pools": {
            k: measure(v) for k, v in json.loads(path.read_bytes())["pools"].items()
        },
    }
    (Path(os.environ["U"]) / "pondpaint.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for k, v in result["pools"].items():
        print(k, v)


if __name__ == "__main__":
    run()
