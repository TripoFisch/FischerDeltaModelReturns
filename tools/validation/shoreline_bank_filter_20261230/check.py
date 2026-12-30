"""Compare production bank tests with independent water/land controls."""

import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely as sh
from mapped import banks, keys
from merge import AUDIT, ROOT
from shapely.geometry import Polygon, box, shape

SAVE = Path(sys.argv[1])
GUARD = Path(sys.argv[2])


def probe_edges(group):
    size = len(group)
    if not size:
        return np.empty((0, 4))
    rows = group[np.linspace(0, size - 1, min(size, 1000), dtype=int)]
    d = rows[:, 2:] - rows[:, :2]
    normal = d[:, ::-1] * [-1, 1]
    normal *= 0.000001 / np.linalg.norm(normal, axis=1)[:, None]
    mid = rows[:, :2] + d * 0.5
    return np.column_stack([mid - normal, mid + normal])


def nearby(path):
    if not path.is_file():
        return np.empty((0, 4))
    pools = json.loads(path.read_bytes())["pools"]
    points = np.array([xy for p in pools.values() for xy in p["points"]])
    xy = points[np.linspace(0, len(points) - 1, min(len(points), 3000), dtype=int)]
    angles = np.arange(8) * np.pi / 4
    steps = np.column_stack([np.cos(angles), np.sin(angles)]) * 30 / 111195
    origin = np.repeat(xy, 8, axis=0)
    delta = np.tile(steps, (len(xy), 1))
    delta[:, 0] /= np.cos(np.radians(origin[:, 1]))
    return np.column_stack([origin, origin + delta])


def diagnose(key, parts, union, bbox, tests, pool):
    variants, bdr, outer, invalid = banks(parts, union)
    w, s, e, n = bbox
    frame = np.array([[w, s, w, n], [w, n, e, n], [e, n, e, s], [e, s, w, s]], float)
    controls = {
        "coast": probe_edges(bdr[outer]),
        "hole": probe_edges(bdr[~outer]),
        "frame": probe_edges(frame),
    }
    controls["target"] = np.asarray(tests, dtype=float).reshape(-1, 4)
    checked = np.vstack(list(controls.values()))
    sh.prepare(union)
    if len(pool):
        lines = sh.linestrings(pool.reshape(-1, 2, 2))
        wet = sh.contains_properly(union, lines)
        starts = sh.contains(union, sh.points(pool[:, :2]))
        controls["wet_pool"] = pool[wet]
        controls["dry_pool"] = pool[starts & ~wet]
        controls["outside_start"] = pool[~starts]
    checked = np.vstack(list(controls.values()))
    filename = SAVE / key
    np.savetxt(filename.with_suffix(".txt"), checked, fmt="%.17g")
    reference = keys(bdr)[0]
    result = {
        "invalid_edges": invalid,
        "paths": {k: len(v) for k, v in controls.items()},
        "candidates": {},
    }
    for variant, segments in variants.items():
        packet = np.vstack([frame, segments]).astype("<f8")
        packet.tofile(filename.with_suffix(".bin"))
        raw = subprocess.check_output(
            [GUARD, filename.with_suffix(".bin"), filename.with_suffix(".txt")]
        ).splitlines()
        assert len(raw) == len(checked) and set(raw) <= {b"true", b"false"}
        clear = np.array(raw) == b"true"
        starts = 0
        scores = {}
        for group, probes in controls.items():
            scores[group] = int(clear[starts : starts + len(probes)].sum())
            starts += len(probes)
        # A covered bank can have different subdivisions. Only count exact segment matches here.
        missing = int(np.sum(~np.isin(reference, keys(segments)[0])))
        result["candidates"][variant] = {
            "edges": len(packet),
            "clear": scores,
            "unmatched_exact": missing,
            "packet_sha256": hashlib.sha256(packet.tobytes()).hexdigest(),
            "outcomes_sha256": hashlib.sha256(clear.tobytes()).hexdigest(),
        }
        assert variant != "exposed" or not missing
    return result


def actual(f):
    name = f.parent.name
    src = json.loads(f.read_bytes())
    parts = sh.get_parts(
        [shape(feat["geometry"]) for feat in src["geojson"]["features"]]
    )
    union = sh.from_wkb((SAVE / (name + ".wkb")).read_bytes())
    targets = [
        t["line"] for t in json.loads((AUDIT / "probes.json").read_bytes())[name]
    ]
    pool = nearby(f.parent / "pool_water.json")
    return name, diagnose(name, parts, union, src["coverage_bbox"], targets, pool)


def synthetic():
    a = Polygon(
        [(1, 1), (3, 1), (3, 3), (1, 3)],
        holes=[[(1.1, 1.1), (1.2, 1.1), (1.2, 1.2), (1.1, 1.2)]],
    )
    parts = np.array(
        [
            a,
            box(3, 1, 4, 3),
            box(4.000001, 1, 5, 3),
            box(5.5, 1, 7, 3),
            box(6, 2, 8, 4),
            box(6, 2, 8, 4),
        ]
    )
    tests = [[2.9, 2, 3.1, 2], [5.9, 2.5, 6.1, 2.5], [2, 2, 2.5, 2]]
    dry = np.array([[1.05, 1.15, 1.25, 1.15], [3.9, 2, 4.1, 2], [6.5, 3.9, 6.5, 4.1]])
    r = diagnose("test", parts, sh.union_all(parts), [0, 0, 10, 5], tests, dry)
    assert r["paths"]["dry_pool"] == 3
    return r


if __name__ == "__main__":
    out = {"synthetic": synthetic()}
    with ProcessPoolExecutor(max_workers=3) as jobs:
        for name, result in jobs.map(
            actual, sorted((ROOT / "regions").glob("*/display_water.json"))
        ):
            out[name] = result
    for name, result in out.items():
        print(name, result["paths"], flush=True)
        for vn, v in result["candidates"].items():
            c = v["clear"]
            print(
                vn,
                v["edges"],
                v["unmatched_exact"],
                c["target"],
                c.get("wet_pool"),
                sum(c.get(k, 0) for k in ["coast", "hole", "frame", "dry_pool"]),
            )
    (SAVE / "safety.json").write_text(json.dumps(out, indent=1) + "\n")
