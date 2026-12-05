"""Describe every Sutter S1 pass on independently mapped historical footprint.

Pixel-centre area is a classification statistic, not true inundated area or
storage. A conservative pixel-boundary band accompanies every area. Conflicting
valid classes in overlapping tiles are excluded, never resolved from the model.
"""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer
from shapely import contains_xy
from shapely.geometry import shape
from shapely.ops import transform, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
from fdmr_adapters.opera import current_tile
from fdmr_store.tiles import TileCache


def classify_overlap(destination, conflict, source):
    """Retain disagreement as unknown, regardless of later overlapping tiles."""
    valid = np.isin(source, [0, 1, 3])
    old_valid = np.isin(destination, [0, 1, 3])
    conflict |= valid & old_valid & (destination != source)
    take = valid & ~old_valid
    destination[take] = source[take]


def main(args):
    if args.output.exists():
        raise FileExistsError("Use a fresh satellite-area output")
    own_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    freeze_path = Path(__file__).with_name("satellite-area-freeze.json")
    if json.loads(freeze_path.read_text())["source_sha256"] != own_hash:
        raise ValueError("Frozen area-analysis source changed")
    catalogue = json.loads(args.catalogue.read_text())
    expected = {g["id"] for g in catalogue["granules"]}
    cache = TileCache(args.cache)
    if set(cache.ids()) != expected:
        raise ValueError(
            "Complete frozen catalogue required; no selected-pass analysis"
        )
    groups = {}
    hashes = {}
    raw_classes = set()
    for tile_id in sorted(cache.ids(), key=lambda i: cache.time(i)):
        z = cache.get(tile_id)
        if not current_tile(z) or int(z["zone"]) != 10 or float(z["dx"]) != 30:
            raise ValueError("Require versioned30mUTM10S1 tiles")
        raw_classes.update(int(v) for v in np.unique(z["wtr"]))
        t = int(z["t"])
        key = next((k for k in groups if 0 <= t - k <= 3600), t)
        groups.setdefault(key, []).append(tile_id)
        hashes[tile_id] = hashlib.sha256(
            (args.cache / (tile_id + ".npz")).read_bytes()
        ).hexdigest()
    source = json.loads(args.geometry.read_text())
    geographic = unary_union([shape(f["geometry"]) for f in source["features"]])
    project = Transformer.from_crs(4326, 32610, always_xy=True).transform
    footprint = transform(project, geographic)
    radius = 15 * math.sqrt(2)
    outer, inner = footprint.buffer(radius), footprint.buffer(-radius)
    xmin, ymin, xmax, ymax = outer.bounds
    x0, y0 = math.floor(xmin / 30) * 30, math.ceil(ymax / 30) * 30
    columns, rows = math.ceil((xmax - x0) / 30), math.ceil((y0 - ymin) / 30)
    xs, ys = np.meshgrid(
        x0 + (np.arange(columns) + 0.5) * 30, y0 - (np.arange(rows) + 0.5) * 30
    )
    inside = contains_xy(footprint, xs, ys)
    fully_inside = contains_xy(inner, xs, ys)
    could_intersect = contains_xy(outer, xs, ys)
    passes = []
    for t, names in groups.items():
        grid = np.full((rows, columns), 255, np.uint8)
        conflict = np.zeros_like(grid, dtype=bool)
        available = np.zeros_like(grid, dtype=bool)
        masked = np.zeros_like(grid, dtype=bool)
        acquisition = []
        for tile_id in names:
            z = cache.get(tile_id)
            acquisition.append(int(z["t"]))
            w = z["wtr"]
            tx = float(z["x0"]) + int(z["col0"]) * 30
            ty = float(z["y0"]) - int(z["row0"]) * 30
            cf, rf = (tx - x0) / 30, (y0 - ty) / 30
            if abs(cf - round(cf)) > 1e-7 or abs(rf - round(rf)) > 1e-7:
                raise ValueError("Tile/grid alignment mismatch; do not silently round")
            dc, dr = round(cf), round(rf)
            r0, c0 = max(0, dr), max(0, dc)
            r1, c1 = min(rows, dr + w.shape[0]), min(columns, dc + w.shape[1])
            if r0 >= r1 or c0 >= c1:
                continue
            crop = w[r0 - dr : r1 - dr, c0 - dc : c1 - dc]
            available[r0:r1, c0:c1] = True
            masked[r0:r1, c0:c1] |= np.isin(crop, [250, 251, 255])
            classify_overlap(grid[r0:r1, c0:c1], conflict[r0:r1, c0:c1], crop)
        valid = np.isin(grid, [0, 1, 3]) & ~conflict
        wet = np.isin(grid, [1, 3]) & valid
        area = lambda mask: float(np.count_nonzero(mask) * 900 / 1e6)
        passes.append(
            {
                "t": t,
                "acquisition_last_t": max(acquisition),
                "tiles": names,
                "footprint_grid_km2": area(inside),
                "valid_classified_km2": area(valid & inside),
                "valid_fraction": float(
                    np.count_nonzero(valid & inside) / np.count_nonzero(inside)
                ),
                "open_water_km2": area((grid == 1) & valid & inside),
                "inundated_vegetation_km2": area((grid == 3) & valid & inside),
                "classified_nonwater_km2": area((grid == 0) & valid & inside),
                "wet_class_km2": area(wet & inside),
                "wet_class_pixel_boundary_bounds_km2": [
                    area(wet & fully_inside),
                    area(wet & could_intersect),
                ],
                "unobserved_or_conflicting_km2": area(inside & ~valid),
                "conflicting_class_km2": area(inside & conflict),
                "outside_available_tile_km2": area(inside & ~available),
                "any_masked_overlap_km2": area(inside & masked),
            }
        )
    result = {
        "status": "classified_area_only",
        "plan_sha256": catalogue["plan_sha256"],
        "catalogue_sha256": hashlib.sha256(args.catalogue.read_bytes()).hexdigest(),
        "geometry_sha256": hashlib.sha256(args.geometry.read_bytes()).hexdigest(),
        "source_sha256": own_hash,
        "raw_wtr_classes_present": sorted(raw_classes),
        "source_freeze_sha256": hashlib.sha256(freeze_path.read_bytes()).hexdigest(),
        "tile_sha256": hashes,
        "footprint_m2_utm10": footprint.area,
        "footprint_pixel_boundary_band_km2": float(
            np.count_nonzero(could_intersect & ~fully_inside) * 900 / 1e6
        ),
        "passes": passes,
        "not_true_dry_or_connected_storage": True,
        "method": "All frozen catalogue passes; group acquisition starts within1h; mask any valid-class overlap disagreement;30m pixel-centre counts with half-diagonal conservative boundary band. No cloud-like masks converted to dry; class0 may include land-cover mask.",
    }
    args.output.mkdir(parents=True)
    (args.output / "area.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(
        json.dumps(
            {
                "passes": len(passes),
                "ranges_km2": {
                    k: [min(r[k] for r in passes), max(r[k] for r in passes)]
                    for k in [
                        "wet_class_km2",
                        "inundated_vegetation_km2",
                        "conflicting_class_km2",
                    ]
                },
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ["cache", "catalogue", "geometry", "output"]:
        parser.add_argument("--" + arg, type=Path, required=True)
    main(parser.parse_args())
