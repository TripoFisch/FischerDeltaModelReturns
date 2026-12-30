"""Reconstruct display areas from the pinned input families. Run outside publication."""

import argparse
import hashlib
import json
from pathlib import Path

import shapely as sh
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform

from fdmr_runner import pool_water as pw
from raw import sources


def surfaces(geom):
    if geom.geom_type == "Polygon":
        return [geom]
    return [p for child in getattr(geom, "geoms", []) for p in surfaces(child)]


def compile_shapes(region, private):
    mapped = json.loads((region / "pool_water.json").read_bytes())["pools"]
    project = Transformer.from_crs(4326, 3310, always_xy=True).transform
    results, shapes = {}, {}
    for key, edges in sources(region, private):
        pool = mapped[key]
        points, area = pw.points(edges)
        assert list(map(list, points)) == pool["points"] and round(area) == pool["area_m2"]
        assert sorted(pool["outline"]) == sorted(path for path in (pw.simplify(list(e)) for e in edges) if len(path) >= 3)
        polygons = pw.polygons(edges)
        current = shape({"type": "MultiPolygon", "coordinates": polygons})
        assert current.is_valid and all(p.exterior.is_ccw and all(not r.is_ccw for r in p.interiors) for p in current.geoms)
        old = sh.MultiPolygon([sh.Polygon(r) for r in pool["outline"]])
        proxy = sh.union_all([piece for poly in old.geoms for piece in surfaces(sh.make_valid(poly))])
        old_m, new_m = transform(project, proxy), transform(project, current)
        samples = sh.points(pool["points"])
        distances = [transform(project, p).distance(new_m) for p in samples if not current.covers(p)]
        raw = list(map(list, edges))
        line_counts = {}
        for line in edges:
            for end in (line[0], line[-1]):
                line_counts[tuple(end)] = line_counts.get(tuple(end), 0) + 1
        assert all(n % 2 == 0 for n in line_counts.values())
        assert current.boundary.difference(sh.node(sh.MultiLineString(raw))).length < 1e-10
        shapes[key] = {"source_sha256": pw.pool_digest(pool), "source": pool["source"], "polygons": polygons}
        results[key] = {
            "input_edges_sha256": hashlib.sha256(json.dumps(edges, separators=(",", ":")).encode()).hexdigest(),
            "segments": len(edges), "parts": len(polygons), "holes": sum(len(p) - 1 for p in polygons),
            "old_valid": old.is_valid, "new_valid": current.is_valid, "sample_count": len(samples),
            "old_outside": int((~sh.covers(proxy, samples)).sum()), "new_outside": len(distances),
            "max_outside_m": round(max(distances, default=0), 3),
            "old_proxy_m2": round(old_m.area), "new_m2": round(new_m.area),
            "old_only_m2": round(old_m.difference(new_m).area), "new_only_m2": round(new_m.difference(old_m).area),
        }
        print(key, *list(results[key].values())[1:], flush=True)
    assert set(shapes) == set(mapped)
    return shapes, results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("region", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    shapes, results = compile_shapes(args.region, args.private)
    for path, body in [
        (args.region / "pool_polygons.json", json.dumps(shapes, separators=(",", ":"))),
        (Path(__file__).with_name("results.json"), json.dumps(results, indent=2)),
    ]:
        if args.write:
            path.write_text(body + "\n", encoding="utf-8")
        else:
            assert json.loads(path.read_bytes()) == json.loads(body), path
