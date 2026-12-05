"""Fractional native-grid overlap with real DWR subbasins in equal-area CRS."""
from __future__ import annotations

import json

import numpy as np
from pyproj import Transformer
from shapely import make_valid
from shapely.geometry import Polygon, shape
from shapely.ops import transform, unary_union


def load_basins(path, plan):
    data = json.loads(path.read_text())
    to_area = Transformer.from_crs(4326, plan["area_crs"], always_xy=True).transform
    basins, properties, repairs = [], [], []
    for feature in data["features"]:
        p = feature["properties"]
        if p["LossMet"] != "Initial+Constant" or p["Subbasin"] != "Natomas Pleasant Grove":
            raise ValueError("unexpected model basin or loss method")
        polygon = transform(to_area, shape(feature["geometry"]))
        if not polygon.is_valid:
            repaired = make_valid(polygon)
            difference = abs(repaired.area - polygon.area) / polygon.area
            if difference > plan["geometry_repair_max_relative_area_change"]:
                raise ValueError("repair changes basin area materially")
            repairs.append({"name": p["NAME"], "relative_area_change": difference})
            polygon = repaired
        basins.append(polygon)
        properties.append({"name": p["NAME"], "area_m2": polygon.area,
                           "initial_mm": p["InitLoss"] * 25.4,
                           "constant_mm_h": p["ConstLoss"] * 25.4,
                           "impervious_fraction": p["PctImp"] / 100,
                           "historical_lag_h_not_used": p["BasinLag"]})
    if len({p["name"] for p in properties}) != 26 or len(basins) != 26:
        raise ValueError("unexpected or duplicate subbasin inventory")
    union = unary_union(basins)
    overlap = (sum(p.area for p in basins) - union.area) / union.area
    if abs(overlap) > plan["geometry_max_overlap_fraction"]:
        raise ValueError("subbasins overlap materially")
    return basins, properties, {"area_m2": union.area, "repairs": repairs,
                                "overlap_fraction": overlap,
                                "legacy_placer_area_mi2": 292,
                                "polygon_area_mi2": union.area / 2589988.110336}


def edges(centres):
    centres = np.asarray(centres, dtype=float)
    delta = np.diff(centres)
    if len(centres) < 2 or not (np.all(delta > 0) or np.all(delta < 0)):
        raise ValueError("grid axes must be strictly monotone")
    return np.r_[centres[0] - delta[0] / 2, (centres[:-1] + centres[1:]) / 2,
                 centres[-1] + delta[-1] / 2]


def cell_polygon(x0, x1, y0, y1, converter, segments):
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    points = []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        for fraction in np.arange(segments) / segments:
            points.append((a[0] + fraction * (b[0] - a[0]), a[1] + fraction * (b[1] - a[1])))
    xx, yy = converter(*np.asarray(points).T)
    return Polygon(zip(xx, yy))


def weights(basins, x, y, native_crs, area_crs, segments=4):
    xe, ye = edges(x), edges(y)
    converter = Transformer.from_crs(native_crs, area_crs, always_xy=True).transform
    reverse = Transformer.from_crs(area_crs, native_crs, always_xy=True).transform
    bounds = transform(reverse, unary_union(basins)).bounds
    ix = np.flatnonzero((np.maximum(xe[:-1], xe[1:]) >= bounds[0])
                       & (np.minimum(xe[:-1], xe[1:]) <= bounds[2]))
    iy = np.flatnonzero((np.maximum(ye[:-1], ye[1:]) >= bounds[1])
                       & (np.minimum(ye[:-1], ye[1:]) <= bounds[3]))
    indices, rows = [], []
    for j in iy:
        for i in ix:
            cell = cell_polygon(xe[i], xe[i+1], ye[j], ye[j+1], converter, segments)
            areas = [cell.intersection(basin).area if cell.intersects(basin) else 0 for basin in basins]
            if max(areas) > 0:
                indices.append(j * len(x) + i)
                rows.append(areas)
    if not rows:
        raise ValueError("grid does not overlap basin")
    return np.asarray(indices, dtype=int), np.asarray(rows, dtype=float).T


def checked_weights(basins, x, y, native_crs, plan):
    ix, w = weights(basins, x, y, native_crs, plan["area_crs"], plan["cell_edge_segments"])
    ix2, w2 = weights(basins, x, y, native_crs, plan["area_crs"], 2 * plan["cell_edge_segments"])
    all_ix = np.union1d(ix, ix2)
    a, b = np.zeros((len(basins), len(all_ix))), np.zeros((len(basins), len(all_ix)))
    a[:, np.searchsorted(all_ix, ix)], b[:, np.searchsorted(all_ix, ix2)] = w, w2
    areas = np.asarray([p.area for p in basins])
    partition_error = np.abs(w.sum(axis=1) - areas) / areas
    l1 = np.abs(a - b).sum(axis=1) / areas
    if (partition_error.max() > plan["grid_partition_max_relative_area_error"]
            or l1.max() > plan["geometry_refinement_max_l1_fraction"]):
        raise ValueError("grid partition or geometry refinement failed")
    return ix, w, {"selected_cells": len(ix), "max_partition_relative_error": float(partition_error.max()),
                   "max_refinement_l1_fraction": float(l1.max())}


def aggregate(values, weights_m2, minimum_fraction):
    values = np.asarray(values, dtype=float)
    valid = np.isfinite(values) & (values >= 0)
    area = weights_m2.sum(axis=1)
    coverage = weights_m2[:, valid].sum(axis=1) / area
    # Divide by complete area, never inflate observed cells into missing land.
    known_mm = (weights_m2[:, valid] @ values[valid]) / area
    complete = ~np.any(weights_m2[:, ~valid] > 0, axis=1)
    means = [float(v) if c >= minimum_fraction and ok else None
             for v, c, ok in zip(known_mm, coverage, complete)]
    return {"mm": means, "valid_area_fraction": coverage.tolist(),
            "known_rain_volume_m3": float((weights_m2[:, valid] @ values[valid]).sum() / 1000)}
