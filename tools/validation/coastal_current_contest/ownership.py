"""Count actual near-Gate radar coverage before/after Bay/coast containment.

Coverage only: no model current scores or inference of missing measurements
from an ownership mask. Uses the same cubic geographic transform contract as
the earlier matched comparison, on the exact serialized geometries.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import controls as c
import numpy as np


def transform(series, prefix, longitude, latitude):
    lon, lat = series[prefix+"_lon"], series[prefix+"_lat"]
    lon0, lat0 = float(lon.mean()), float(lat.mean())

    def basis(lo, la):
        a, b = np.asarray(lo, float)-lon0, np.asarray(la, float)-lat0
        return np.column_stack([a**i*b**j for i in range(4) for j in range(4-i)])

    design = basis(lon, lat)
    coeff = np.linalg.lstsq(design, np.column_stack([series[prefix+"_x"], series[prefix+"_y"]]), rcond=None)[0]
    miss = float(np.linalg.norm(design@coeff-np.column_stack([series[prefix+"_x"], series[prefix+"_y"]]), axis=1).max())
    if miss > 1:
        raise ValueError("Declared geographic transform tolerance exceeded")
    return basis(longitude, latitude)@coeff, miss


def describe(mask, finite):
    data = finite[:, mask]
    return {"geographic_cells": int(mask.sum()), "finite_pairs": int(data.sum()),
            "observed_cells": int(data.any(axis=0).sum()), "observed_hours": int(data.any(axis=1).sum())}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("series", type=Path)
    ap.add_argument("radar", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    if args.out.exists():
        raise ValueError("Preserve existing coverage receipts")
    with np.load(args.series) as z:
        series = {k: z[k] for k in z.files if k == "t" or any(k == p+s for p in ["coast", "full_bay"] for s in ["_x", "_y", "_lat", "_lon"])}
    radar = c.arrays(args.radar)
    lon, lat = np.meshgrid(radar["lon"], radar["lat"])
    lon, lat = lon.ravel(), lat.ravel()
    gate = (lat >= 37.72) & (lat <= 37.90) & (lon >= -122.65) & (lon <= -122.40)
    ids = c.unique(series["t"][:-1], radar["t"], .01)
    finite = (np.isfinite(radar["u"])[ids] & np.isfinite(radar["v"])[ids]).reshape(len(ids), -1)
    result = {"source_sha256": c.sha(__file__), "series_sha256": c.sha(args.series), "radar_sha256": c.sha(args.radar),
              "window_unix": [float(series["t"][0]), float(series["t"][-1])], "hours": len(ids),
              "near_Gate_box_south_north_west_east": [37.72, 37.90, -122.65, -122.40],
              "raw_before_any_mesh_mask": describe(gate, finite), "meshes": {}}
    contained = {}
    for name, prefix in [("coast", "coast"), ("bay", "full_bay")]:
        path = args.series.parent/"branches/control/geometry"/(name+".json")
        geo = json.loads(path.read_text())
        points, miss = transform(series, prefix, lon, lat)
        found, _ = c.METRICS._model.containing_weights(geo["x"], geo["y"], np.asarray(geo["triangles"], int), points[:, 0], points[:, 1])
        contained[name] = found >= 0
        result["meshes"][name] = {**describe(gate & contained[name], finite), "geometry_sha256": c.sha(path), "projection_max_node_miss_m": miss}
    result["both_meshes"] = describe(gate & contained["bay"] & contained["coast"], finite)
    result["neither_mesh"] = describe(gate & ~contained["bay"] & ~contained["coast"], finite)
    result["interpretation"] = "Raw geographical radar availability and mesh ownership are separate. Zero coast-only pairs does not imply unavailable Golden Gate observations. This receipt measures support, not current skill or dye accuracy."
    c.write(args.out, result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
