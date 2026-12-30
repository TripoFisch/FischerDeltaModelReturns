"""Independent ring, linework and structure checks against unedited display masks."""

import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import shapely as sh
from mapped import edges, keys
from merge import AUDIT, ROOT
from pyproj import Transformer
from shapely.geometry import Polygon, box, mapping, shape

HERE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1])
SAVE = BASE / "invalid"
REPLAY = json.loads(
    (HERE.with_name("shoreline_pool_replay_20261230") / "receipt.json").read_bytes()
)
ACTIVE = json.loads((ROOT / "ui/src/ui/bankManifest.json").read_bytes())


def direct(bad, xy):
    # Cast eastward rays, collecting rings of odd crossing count.
    # Count the outline and each hole independently within its own part.
    rings, owner = sh.get_rings(bad, return_index=True)
    coords, ix = sh.get_coordinates(rings, return_index=True)
    good = (ix[:-1] == ix[1:]) & (coords[:-1, 1] != coords[1:, 1])
    x, y = coords[:-1][good].T
    u, v = coords[1:][good].T
    ring = ix[:-1][good]
    tree = sh.STRtree(
        sh.linestrings(np.stack([coords[:-1][good], coords[1:][good]], axis=1))
    )
    first = np.r_[True, owner[1:] != owner[:-1]]
    answers = []
    for start in range(0, len(xy), 256):
        p = xy[start : start + 256]
        rays = sh.linestrings(np.stack([p, p + [400.0, 0]], axis=1))
        i, j = tree.query(rays)
        cx, cy = p[i].T
        hit = ((y[j] > cy) != (v[j] > cy)) & (
            cx < x[j] + (cy - y[j]) * (u[j] - x[j]) / (v[j] - y[j])
        )
        pid = i[hit]
        rid = ring[j[hit]]
        ids, n = np.unique(pid * len(rings) + rid, return_counts=True)
        pos, ri = np.divmod(ids[n % 2 == 1], len(rings))
        flat = pos * len(bad) + owner[ri]
        valid = np.setdiff1d(flat[first[ri]], flat[~first[ri]])
        answers.append(np.isin(np.arange(len(p)), valid // len(bad)))
    return np.concatenate(answers)


def pieces(g):
    if g.geom_type.startswith("Multi") or g.geom_type == "GeometryCollection":
        for p in g.geoms:
            yield from pieces(p)
    elif not g.is_empty:
        yield g


def evaluate(name, parts, safe, starts, context):
    invalid = parts[~sh.is_valid(parts)]
    result = {"flagged": len(invalid)}
    sh.prepare(safe)
    if not len(invalid):
        result["valid_only_disagree"] = int(
            np.count_nonzero(sh.covers(safe, sh.points(starts)) != context)
        )
        return result
    raw = edges(invalid)[0]
    tree = sh.STRtree(sh.linestrings(raw.reshape(-1, 2, 2)))
    samples = []
    repeated = []
    for poly in invalid:
        seg = edges([poly])[0]
        take = seg[np.linspace(0, len(seg) - 1, min(len(seg), 180), dtype=int)]
        centre = (take[:, :2] + take[:, 2:]) * 0.5
        normal = (take[:, 2:] - take[:, :2])[:, ::-1] * [-1.0, 1.0]
        normal *= 0.0000005 / np.linalg.norm(normal, axis=1)[:, None]
        samples.extend([centre - normal, centre + normal])
        c, n = np.unique(seg[:, :2], axis=0, return_counts=True)
        repeated.extend(c[n > 1])
    probes = np.vstack(samples)
    coords = np.vstack([starts, probes, np.array(repeated).reshape(-1, 2)])
    if name == "synthetic":
        template = {
            "schema": 1,
            "scope": "display-only",
            "coverage_bbox": [-1, -1, 20, 20],
            "reaches": ["test"],
            "geojson": {
                "type": "FeatureCollection",
                "features": [
                    {"type": "Feature", "geometry": mapping(g)} for g in parts
                ],
            },
        }
    else:
        template = None
    wet = np.array(
        json.loads(
            subprocess.check_output(
                ["node", "--experimental-strip-types", HERE / "inside.mjs", name],
                input=json.dumps([coords.tolist(), template]).encode(),
                stderr=subprocess.DEVNULL,
                cwd=ROOT,
            )
        )
    )
    if context is not None:
        assert np.array_equal(wet[: len(starts)], context)
    pts = sh.points(coords)
    ambiguous = np.zeros(len(pts), dtype=bool)
    ambiguous[tree.query(pts, predicate="dwithin", distance=1e-10)[0]] = True
    existing = sh.covers(safe, pts)
    result.update(
        starts=len(starts),
        probe_positions=len(probes),
        repeated=len(repeated),
        ambiguous=int(ambiguous.sum()),
        edges=len(raw),
    )
    methods = {"valid_only": existing, "parity": existing | direct(invalid, coords)}
    project = Transformer.from_crs(4326, 6933, always_xy=True).transform
    for method in ("linework", "structure"):
        repaired = list(
            pieces(sh.GeometryCollection(sh.make_valid(invalid, method=method)))
        )
        area = sh.union_all([p for p in repaired if p.geom_type == "Polygon"])
        sh.prepare(area)
        methods[method] = existing | sh.covers(area, pts)
        result[method + "_remnants"] = sum(p.geom_type != "Polygon" for p in repaired)
        result[method + "_extra_m2"] = round(
            float(sh.transform(area.difference(safe), project, interleaved=False).area),
            1,
        )
    for m, a in methods.items():
        diff = a != wet
        result[m] = {
            "inside_mismatch": int((diff & ~ambiguous).sum()),
            "boundary_mismatch": int((diff & ambiguous).sum()),
            "start_mismatch": int(diff[: len(starts)].sum()),
            "false_wet": int((diff & a & ~ambiguous).sum()),
        }
    if name != "synthetic":
        packet = BASE / "walk" / (name + ".packet")
        if name in ACTIVE:
            assert (
                hashlib.sha256(packet.read_bytes()).hexdigest()
                == ACTIVE[name]["target"]
            )
            placed = np.fromfile(packet, dtype="<f8").reshape(-1, 4)
        else:
            placed = edges(parts)[0]
        result["unprotected"] = int((~np.isin(keys(raw)[0], keys(placed)[0])).sum())
        fields = {}
        for label in ["control", "admitted"]:
            tests = []
            for seed, run in REPLAY[name]["runs"].items():
                if label == "control":
                    data = SAVE / (name + "-" + seed + ".bin")
                else:
                    data = BASE / "walk" / (name + "-" + seed + ".bin")
                    assert (
                        hashlib.sha256(data.read_bytes()).hexdigest()
                        == run["new_steps_sha256"]
                    )
                lines = sh.linestrings(np.fromfile(data, dtype="<f8").reshape(-1, 2, 2))
                near = np.unique(
                    tree.query(lines, predicate="dwithin", distance=0.0003)[0]
                )
                crosses = np.unique(tree.query(lines[near], predicate="intersects")[0])
                tests.append(
                    {"tested": len(lines), "near": len(near), "touches": len(crosses)}
                )
            fields[label] = tests
        result["paths"] = fields
    return result


def region(path):
    name = path.parent.name
    data = path.read_bytes()
    assert (
        hashlib.sha256(data).hexdigest()
        == json.loads((AUDIT / (name + ".json")).read_bytes())["source"]
    )
    source = json.loads(data)
    parts = sh.get_parts([shape(f["geometry"]) for f in source["geojson"]["features"]])
    safe = sh.from_wkb((BASE / (name + ".wkb")).read_bytes())
    rows = json.loads((BASE / "atlas" / "mask.json").read_bytes())[name]
    xy = np.array([p for r in rows for p in r["points"]])
    wet = np.array([w for r in rows for w in r["wet"]])
    return name, evaluate(name, parts, safe, xy, wet)


def test():
    bad = Polygon(
        [(1, 1), (6, 1), (6, 6), (1, 6)],
        holes=[[(2, 2), (4, 4), (2, 4), (4, 2), (2, 2)]],
    )
    crossed = Polygon([(7, 1), (11, 5), (7, 5), (11, 1)])
    good = Polygon(
        [(12, 1), (16, 1), (16, 6), (12, 6)],
        holes=[[(13, 2), (13, 4), (15, 4), (15, 2)]],
    )
    island = box(13.5, 2.5, 14.5, 3.5)
    valid = [good, island, box(16, 1, 16.0000001, 6), box(16.0000002, 1, 17, 6)]
    pts = np.array(
        [
            [x, y]
            for x in np.r_[np.arange(1.07, 17, 0.19), 16.00000005, 16.00000015]
            for y in np.arange(1.17, 6, 0.23)
        ]
    )
    return evaluate(
        "synthetic", np.array([bad, crossed, *valid]), sh.union_all(valid), pts, None
    )


if __name__ == "__main__":
    results = {"synthetic": test()}
    with ProcessPoolExecutor(max_workers=2) as pool:
        for name, r in pool.map(
            region, sorted((ROOT / "regions").glob("*/display_water.json"))
        ):
            print(
                name,
                r.get("valid_only_disagree", r.get("parity")),
                r.get("linework"),
                r.get("structure"),
                flush=True,
            )
            results[name] = r
    (SAVE / "report.json").write_text(json.dumps(results, indent=2) + "\n")
