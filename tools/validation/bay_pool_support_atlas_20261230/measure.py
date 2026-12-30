"""Separate real sampled pools from single-cell positions and unsupported records."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely as sh
from fdmr_runner.pool_water import mapped_pools
from pyproj import Transformer
from shapely.geometry import Polygon

BAY = "sf-bay-delta"
ROOT = Path(__file__).resolve().parents[3]
SUMMARY = Path(__file__).resolve().parent.with_name("shoreline_pool_replay_20261230")
REPLAY = json.loads((SUMMARY / "receipt.json").read_bytes())
FOLDER = Path(sys.argv[1])


def assess(region, rows):
    ref = sh.from_wkb((FOLDER.parent / (region + ".wkb")).read_bytes())
    sh.prepare(ref)
    pools = mapped_pools(ROOT / "regions" / region)
    w, s, e, n = json.loads(
        (ROOT / "regions" / region / "display_water.json").read_bytes()
    )["coverage_bbox"]
    if region == BAY:
        transform = Transformer.from_crs(4326, 32610, always_xy=True).transform
        proj = sh.transform(ref, transform, interleaved=False)
        tree = sh.STRtree(sh.get_parts(proj))
    groups = defaultdict(list)
    for r in rows:
        if not r["points"]:
            label = "no points"
        elif region != BAY:
            label = r["reach"]
        elif len(r["points"]) == 1:
            label = "one point " + r["id"].split(":")[0]
        else:
            label = r["id"]
        groups[label].append(r)
    results = {}
    for label, items in sorted(groups.items()):
        counts = Counter(p for r in items for p in map(tuple, r["points"]))
        q = {
            "records": len(items),
            "positions": sum(counts.values()),
            "duplicates": sum(counts.values()) - len(counts),
        }
        results[label] = q
        if not counts:
            q["empty_ids"] = [r["id"] for r in items][:8]
            continue
        xy = np.asarray([p for r in items for p in r["points"]])
        pts = sh.points(xy)
        valid = sh.covers(ref, pts)
        wet = np.array([p for r in items for p in r["wet"]])
        base = np.array([p for r in items for p in r["base"]])
        outside = (xy[:, 0] < w) | (xy[:, 0] > e) | (xy[:, 1] < s) | (xy[:, 1] > n)
        q.update(
            wet=int(wet.sum()),
            unsupported=int((~wet).sum()),
            restored=int((wet & ~base).sum()),
            outside=int(outside.sum()),
            disagree=int((valid != wet).sum()),
        )
        if label in pools:
            entry = pools[label]
            q["source_match"] = entry["points"] == xy.tolist()
            shape = sh.union_all(
                [Polygon(p[0], p[1:]) for p in entry.get("polygons", [])]
            )
            q["missing_inside_pool"] = int((sh.covers(shape, pts) & ~wet).sum())
        if region == BAY and (~wet).any():
            points = sh.transform(pts[~wet], transform, interleaved=False)
            _, d = tree.query_nearest(points, return_distance=True, all_matches=False)
            assert len(d) == len(points)
            q["distance_m_p50_p90_max"] = (
                np.quantile(d, [0.5, 0.9, 1]).round(2).tolist()
            )
            q["beyond_50_m"] = int((d > 50).sum())
        print(region, label, q, flush=True)
    assert sum(x.get("unsupported", 0) for x in results.values()) == sum(
        a["dryStarts"] for a in REPLAY[region]["runs"]["773316326456799"]["rows"]
    )
    return results


data = json.loads((FOLDER / "mask.json").read_bytes())
out = {k: assess(k, v) for k, v in data.items()}
(FOLDER / "atlas.json").write_text(json.dumps(out, indent=2) + "\n")
