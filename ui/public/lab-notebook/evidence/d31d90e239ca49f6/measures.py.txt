"""Check surveyed-cell geometry against the original ground grid and independent images."""

import hashlib
import json
import tomllib
from pathlib import Path

import numpy as np
import shapely as sh
from candidate import terrain_outline
from fdmr_plugins.flooded import KY, ground
from fdmr_runner import pool_water as pw
from pyproj import Geod
from season import BASE, BAY, PROJ, classifications
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[3]
GEOD = Geod(ellps="WGS84")


def describe(block, kx, ids):
    original = np.array([block.where(int(i)) for i in ids])
    exact = np.array([block.where(int(i), longitude_m=kx) for i in ids])
    _, _, meters = GEOD.inv(*original.T, *exact.T)
    return {
        "cells": len(ids),
        "kx": kx,
        "eastward_median_m": float(np.median((exact[:, 0] - original[:, 0]) * kx)),
        "geod_m_min_median_max": np.quantile(meters, [0, 0.5, 1]).tolist(),
    }


def footprint(region, params, key, folder):
    srcfile = region / params["cells"]
    before, size, close, _ = pw.cells_of(region, params)
    legacy = pw.cells_outline(before, size, close=close)
    tests = terrain_outline(region, params)
    if tests is None:
        assert "bins" in json.loads(srcfile.read_bytes())
        return {"unchanged_bins": len(before)}
    block = ground.read_block(srcfile)
    kx = ground.raster_longitude_m(region, srcfile.stem, block)
    ids = np.flatnonzero(np.asarray(block.bed) <= params["below_m"])
    # Derive the extent independently around every true terrain centre.
    centres = np.array([block.where(int(i), longitude_m=kx) for i in ids])
    boxes = sh.box(
        centres[:, 0] - size / (2 * kx),
        centres[:, 1] - size / (2 * KY),
        centres[:, 0] + size / (2 * kx),
        centres[:, 1] + size / (2 * KY),
    )
    reference = sh.union_all(boxes)
    area = reference.area * kx * KY
    canonical = sh.union_all(
        [Polygon(a[0], a[1:]) for a in pw.mapped_pools(region)[key]["polygons"]]
    )
    listed = next(
        r
        for r in json.loads((BASE / "atlas" / "mask.json").read_bytes())[BAY]
        if r["id"] == key
    )
    original = np.array(listed["points"])
    out = describe(block, kx, ids)
    out["area_m2"] = area
    out["asset_sha256"] = hashlib.sha256(srcfile.read_bytes()).hexdigest()
    out["samples_outside_true_cells"] = int(
        (~sh.covers(reference, sh.points(original))).sum()
    )
    water = sh.from_wkb((BASE / (BAY + ".wkb")).read_bytes())
    sh.prepare(water)
    for name, rings in [("legacy", legacy), ("corrected", tests)]:
        geom = sh.union_all([Polygon(a[0], a[1:]) for a in pw.polygons(rings)])
        pts, reported = pw.points(rings)
        loc = np.asarray(pts)
        labels = classifications(np.column_stack(PROJ(*loc.T)))[:, :, 4]
        p = sh.points(loc)
        stat = {
            "area_m2": geom.area * kx * KY,
            "geographic_sampler_area_m2": reported,
            "symmetric_difference_m2": geom.symmetric_difference(reference).area
            * kx
            * KY,
            "difference_vs_archived_m2": geom.symmetric_difference(canonical).area
            * kx
            * KY,
            "source_centres_missed": int((~sh.covers(geom, sh.points(centres))).sum()),
            "same_points": np.array_equal(loc, original),
            "sample_count": len(loc),
            "outside": int((~sh.covers(reference, p)).sum()),
            "on_mask": int(sh.covers(water, p).sum()),
            "older_points_outside": int((~sh.covers(geom, sh.points(original))).sum()),
            "water": (labels == 6).sum(axis=0).tolist(),
            "land": np.isin(labels, [4, 5]).sum(axis=0).tolist(),
        }
        out[name] = stat
        print(name, stat)
        if name == "corrected":
            assert (
                abs(area - stat["area_m2"]) < 0.01
                and stat["symmetric_difference_m2"] < 0.01
            )
            assert stat["sample_count"] == len(original)
    return out


def run():
    records = {"blocks": {}, "pools": {}, "checks": {}}
    for f in sorted((ROOT / "regions").glob("*/ground/*.json")):
        block = ground.read_block(f)
        scale = ground.raster_longitude_m(f.parents[1], f.stem, block)
        result = describe(block, scale, np.flatnonzero(np.isfinite(block.bed)))
        records["blocks"][f.stem] = result
        print(f.stem, result)
    for f in sorted((ROOT / "regions").glob("*/dsm2.toml")):
        for k, d in tomllib.loads(f.read_text()).get("pool_water", {}).items():
            if "cells" in d:
                records["pools"][k] = footprint(f.parent, d, k, BASE)
    for lat in (-31.0, 38.235, 52.0, 61.0):
        path = BASE / "coord" / str(lat)
        (path / "ground").mkdir(parents=True, exist_ok=True)
        width = ground.metres_per_lon(lat)
        south = lat - 1.5 * 100 / KY
        east = 2 + 4 * 100 / width
        (path / "ground.toml").write_text(
            f'[[area]]\nname="pond"\nbox=[2,{south},{east},{lat + 1.5 * 100 / KY}]\n'
        )
        data = {
            "nx": 4,
            "ny": 3,
            "dx": 100.0,
            "lat0": south,
            "lon0": 2.0,
            "manning": 0.03,
            "bed": [0, 0, 0, 0, 0, None, 0, 0, 0, 0, 0, 0],
            "breaches": [],
            "assumptions": [],
        }
        test = {"cells": "ground/pond.json", "below_m": 1}
        (path / test["cells"]).write_text(json.dumps(data))
        result = pw.polygons(terrain_outline(path, test))
        shape = Polygon(result[0][0], result[0][1:])
        assert len(result) == 1 and len(shape.interiors) == 1
        assert abs(shape.area * width * KY - 110000) < 1e-4
        assert not sh.intersects_xy(shape, 2 + 150 / width, south + 150 / KY)
        data["lon0"] += 0.1
        (path / test["cells"]).write_text(json.dumps(data))
        assert terrain_outline(path, test) is None
        records["checks"][str(lat)] = {
            "area_m2": shape.area * width * KY,
            "hole": True,
            "stale": True,
        }
    (BASE / "coord" / "metrics.json").write_text(
        json.dumps(records, indent=1, default=int) + "\n"
    )


if __name__ == "__main__":
    run()
