"""Map-boundary closure controls on published points. No changes to map data."""

import itertools
import json
import os
from pathlib import Path

import numpy as np
import shapely as sh
from pondsites import ROOT, digest, stations, unmatched


def loops(edges):
    merged = sh.line_merge(sh.MultiLineString(edges))
    pieces = [list(r.coords) for r in sh.get_parts(merged)]
    closed = [r for r in pieces if r[0] == r[-1] and len(r) >= 4]
    return closed, sum(len(r) - 1 for r in pieces if r not in closed)


def contains(edges, points):
    """Same odd crossing convention for closed rings or a set of open pieces."""
    x, y = np.asarray(points, dtype=float).T
    mask = np.zeros_like(x, dtype=bool)
    for line in edges:
        for (x0, y0), (x1, y1) in itertools.pairwise(line):
            if y0 != y1:
                mask ^= ((y0 > y) != (y1 > y)) & (
                    x < x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                )
    return mask


def inspect(record, locations):
    edges = record["outline"]
    merged, dropped = loops(edges)
    naive = [r if r[0] == r[-1] else r + [r[0]] for r in edges]
    sample = record["points"]
    xy = np.vstack(edges)
    lat = np.unique(xy[:, 1])
    probes = np.column_stack(
        (np.full(len(lat) - 1, xy[:, 0].min() - 0.01), 0.5 * (lat[:-1] + lat[1:]))
    )
    site = list(locations)
    rows = {}
    for k, segments in [("raw", edges), ("cycles", merged), ("bridge", naive)]:
        covered = contains(segments, sample)
        outside = contains(segments, probes)
        admitted = contains(segments, list(locations.values()))
        rows[k] = {
            "odd": unmatched(segments),
            "lines": len(segments),
            "unclosed": sum(x[0] != x[-1] for x in segments),
            "covered": int(covered.sum()),
            "outside": int(outside.sum()),
            "sites": [name for name, ok in zip(site, admitted, strict=True) if ok],
        }
    return {
        "points": len(sample),
        "probes": len(probes),
        "discarded_edges": dropped,
        "variants": rows,
    }


def run():
    source = (
        ROOT.parents[2]
        / "docs/lab-notebook/snapshots/heat216-pondoutline-20261230/regions/sf-bay-delta/pool_water.json"
    )
    locations = stations()[0]
    tests = json.loads((ROOT / "pondsites.json").read_bytes())["sites"]
    xy = {
        r["source"] + "/" + r["site"] + f"/{i}": x
        for r in tests
        for i, x in enumerate(sorted(locations[(r["source"], r["site"])]))
    }
    report = {
        "map": digest(source),
        "support": digest(ROOT / "pondsites.json"),
        "sites": len(xy),
        "pools": {
            k: inspect(v, xy)
            for k, v in json.loads(source.read_bytes())["pools"].items()
        },
    }
    (Path(os.environ["U"]) / "pondoutline.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    for k, v in report["pools"].items():
        print(
            k,
            v["points"],
            v["probes"],
            v["discarded_edges"],
            [
                (r["covered"], r["outside"], r["odd"], r["sites"])
                for r in v["variants"].values()
            ],
        )


if __name__ == "__main__":
    run()
