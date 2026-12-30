"""Find segment probes strictly inside the union of valid mapped water."""

import hashlib
import json
from itertools import pairwise
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
REGIONS = HERE.parents[2] / "regions"


def candidate(a, b):
    # Try the longest source edge inside the second polygon first.
    for u, v in ((a, b), (b, a)):
        inner = u.boundary.intersection(v)
        segments = []
        for part in sh.get_parts(inner):
            if part.geom_type != "LineString":
                continue
            for p, q in pairwise(np.asarray(part.coords)):
                segments.append((np.linalg.norm(q - p), p, q))
        for length, p, q in sorted(segments, key=lambda row: -row[0])[:4]:
            if length < 1.0e-5:
                continue
            normal = np.array([p[1] - q[1], q[0] - p[0]]) / length
            c = 0.5 * (p + q)
            line = sh.LineString([c - normal * 0.00001, c + normal * 0.00001])
            if u.union(v).contains_properly(line):
                return list(line.coords)
    return None


def probes(p):
    region = p.parent.name
    record = json.loads((HERE / (region + ".json")).read_bytes())
    assert hashlib.sha256(p.read_bytes()).hexdigest() == record["source"]
    data = json.loads(p.read_bytes())
    parts = sh.get_parts([shape(f["geometry"]) for f in data["geojson"]["features"]])
    cloud = p.parent / "pool_water.json"
    tree = None
    if cloud.is_file():
        pools = json.loads(cloud.read_bytes())["pools"]
        xy = np.array([p for r in pools.values() for p in r["points"]])
        tree = cKDTree(xy)
    tests = []
    for kind in ("overlap", "seam"):
        rows = [r for r in record["conflicts"] if r[2] == kind]
        if not rows:
            continue
        hits = 0
        if tree is not None:
            # Also target contacts near a real pool, independent of use in a cycle.
            near = []
            for i, j, k, own in rows:
                b = parts[i].bounds
                c = parts[j].bounds
                pt = [0.5 * (max(b[h], c[h]) + min(b[h + 2], c[h + 2])) for h in (0, 1)]
                near.append(tree.query(pt)[0])
            rows = [rows[i] for i in np.argsort(near)[:100]] + [
                rows[i]
                for i in np.linspace(0, len(rows) - 1, min(len(rows), 80), dtype=int)
            ]
        else:
            rows = [
                rows[i]
                for i in np.linspace(0, len(rows) - 1, min(len(rows), 80), dtype=int)
            ]
        seen = set()
        for i, j, k, own in rows:
            if (i, j) in seen:
                continue
            seen.add((i, j))
            line = candidate(parts[i], parts[j])
            if line is None:
                continue
            pos = np.mean(line, axis=0)
            pool = None
            if tree is not None:
                _, index = tree.query(pos)
                pool = round(
                    float(
                        111195
                        * np.linalg.norm(
                            (pos - xy[index]) * [np.cos(np.radians(pos[1])), 1.0]
                        )
                    ),
                    2,
                )
            tests.append(
                {"kind": kind, "parts": [i, j], "line": line, "pool_point_m": pool}
            )
            hits += 1
            if hits >= 20:
                break
    return tests


if __name__ == "__main__":
    out = {
        p.parent.name: probes(p) for p in sorted(REGIONS.glob("*/display_water.json"))
    }
    print(json.dumps(out, indent=1))
