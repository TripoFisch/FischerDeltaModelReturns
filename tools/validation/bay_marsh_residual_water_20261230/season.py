"""Assess residual pool locations on the pinned 20 m grid, with no network access."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import rasterio as rio
import shapely as sh
from pyproj import Transformer
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.with_name("water_support_20261230")
ARCHIVE, BASE = map(Path, sys.argv[1:3])
BAY = "sf-bay-delta"
DATES = json.loads((PRIOR / "hull-results.json").read_bytes())["acquisitions"]
PROJ = Transformer.from_crs(4326, 32610, always_xy=True).transform
SITES = ["liberty", "mccormack_williamson"]


def classifications(xy):
    grid = rio.Affine(20, 0, 600000, 0, -20, 4300020)
    rows = np.floor((grid.f - xy[:, 1]) / 20).astype(int)
    cols = np.floor((xy[:, 0] - grid.c) / 20).astype(int)
    top, left = rows.min() - 1, cols.min() - 1
    window = Window(
        int(left), int(top), int(cols.max() - left + 2), int(rows.max() - top + 2)
    )
    centre = np.column_stack([grid.c + 20 * cols + 10, grid.f - 20 * rows - 10])
    assert np.max(np.abs(centre - xy)) <= 10
    assert sorted(DATES) == [f"{y}-{m:02d}" for y in (2025, 2026) for m in (2, 3, 7, 9)]
    results = []
    for day in sorted(DATES):
        r = DATES[day]
        path = ARCHIVE / (r["item"] + ".tif")
        assert day == r["time"][:7]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r["sha256"]
        with rio.open(path) as ds:
            assert ds.crs.to_epsg() == 32610 and ds.nodata == 0 and ds.transform == grid
            assert np.array_equal(
                np.array(rio.transform.rowcol(ds.transform, *xy.T)),
                np.array([rows, cols]),
            )
            block = ds.read(1, window=window)
        rr, cc = np.mgrid[-1:2, -1:2]
        a = block[
            (rows - top)[:, None] + rr.ravel(), (cols - left)[:, None] + cc.ravel()
        ]
        assert a.max() <= 11
        results.append(a)
    return np.stack(results, axis=1)


def count(a):
    return int(np.count_nonzero(a))


def stats(z):
    # Columns are the four months in 2025, followed by the same months in 2026.
    dry = (z == 4) | (z == 5)
    wet = z == 6
    seen = dry | wet
    enough = (seen.sum(axis=1) >= 6) & (seen[:, :4, :] | seen[:, 4:, :]).all(axis=1)
    persist = ~dry.any(axis=1) & enough
    land = ~wet.any(axis=1) & enough
    paired_wet = wet[:, :4, 4] & wet[:, 4:, 4]
    paired_land = dry[:, :4, 4] & dry[:, 4:, 4]
    by_month = {}
    for i, m in enumerate(["02", "03", "07", "09"]):
        categories = [
            paired_wet[:, i],
            paired_land[:, i],
            wet[:, i, 4] & dry[:, 4 + i, 4],
            dry[:, i, 4] & wet[:, 4 + i, 4],
        ]
        by_month[m] = dict(
            zip(
                ["both_water", "both_land", "water_land", "land_water"],
                map(count, categories),
                strict=True,
            )
        )
        by_month[m]["incomplete"] = len(z) - sum(by_month[m].values())
    by_date = {}
    for i, day in enumerate(sorted(DATES)):
        other = Counter(map(int, z[:, i, 4][~seen[:, i, 4]]))
        by_date[day] = {
            "water": count(wet[:, i, 4]),
            "land": count(dry[:, i, 4]),
            "excluded": dict(sorted(other.items())),
        }
    return {
        "n": len(z),
        "centre_water": count(persist[:, 4]),
        "all_eight_water": count(wet[:, :, 4].all(axis=1)),
        "centre_land": count(land[:, 4]),
        "mixed": count(enough[:, 4] & ~persist[:, 4] & ~land[:, 4]),
        "uncertain": count(~enough[:, 4]),
        "water_3x3": count(persist.all(axis=1)),
        "land_3x3": count(land.all(axis=1)),
        "water_with_land_neighbour": count(persist[:, 4] & dry.any(axis=(1, 2))),
        "repeat_switch": count(paired_land.any(axis=1) & paired_wet.any(axis=1)),
        "years": by_date,
        "paired": by_month,
    }


def run():
    arch = ARCHIVE / "data" / BAY / "delta.json"
    sha = json.loads((PRIOR / "inputs.json").read_bytes())[BAY]["geometry"]["delta"]
    assert hashlib.sha256(arch.read_bytes()).hexdigest() == sha
    src = {r["id"]: r for r in json.loads(arch.read_bytes())["pools"]}
    records = {
        r["id"]: r for r in json.loads((BASE / "atlas" / "mask.json").read_bytes())[BAY]
    }
    mask = sh.from_wkb((BASE / (BAY + ".wkb")).read_bytes())
    tree = sh.STRtree(sh.get_parts(sh.transform(mask, PROJ, interleaved=False)))
    out = {
        "source": "Contains modified Copernicus Sentinel data 2025 and 2026",
        "sites": {},
    }
    for site, expected, old in zip(SITES, [332, 642], [1081, 819], strict=True):
        row = records[site]
        assert row["points"] == src[site]["points"]
        xy = np.column_stack(PROJ(*np.array(row["points"]).T))
        data = classifications(xy)
        wet = np.array(row["wet"])
        base = np.array(row["base"])
        assert count(~wet) == expected and count(wet & ~base) == old
        assert np.all(wet[base])
        dist = np.zeros(len(wet))
        pair, dd = tree.query_nearest(
            sh.points(xy[~wet]), return_distance=True, all_matches=False
        )
        dist[np.flatnonzero(~wet)[pair[0]]] = dd
        groups = {
            "missing": ~wet,
            "added": wet & ~base,
            "base": base,
            "near": ~wet & (dist <= 50),
            "far": ~wet & (dist > 50),
        }
        order = {name: stats(data[use]) for name, use in groups.items()}
        out["sites"][site] = order
        for name, s in order.items():
            print(
                site,
                name,
                [
                    s[k]
                    for k in [
                        "n",
                        "centre_water",
                        "all_eight_water",
                        "centre_land",
                        "mixed",
                        "uncertain",
                        "water_3x3",
                        "land_3x3",
                        "water_with_land_neighbour",
                        "repeat_switch",
                    ]
                ],
            )
        print(order["missing"]["paired"])
        print(order["missing"]["years"])
    (BASE / "season" / "counts.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    run()
