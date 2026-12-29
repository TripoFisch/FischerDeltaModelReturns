"""Liberty Island stage-dependent storage experiments on unchanged openings.

The NHD outline limits the domain. The DEM provides the relative distribution
of wet area, and the original water inventory fixes effective deep storage.
All coordinates, activation levels and concentrations stay in the original
frames. Use apply(net, h, arm, root) immediately after network.read.
"""

from __future__ import annotations

import hashlib
import heapq
import json
import math
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.windows import from_bounds

POOL = "liberty"
REGION = Path("regions/sf-bay-delta/pool_water.json")
DEM = "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
GEOM = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
FT = 0.3048
# CDFW Liberty Island Ecological Reserve Land Management Plan, Table 2-3.
# https://nrm.dfg.ca.gov/FileHandler.ashx?DocumentID=102437#page=58
MLLW, MTL, MHW = 2 * FT, 4.22 * FT, 5.8 * FT
PERIOD = 12.4206 * 3600
CELL = 10.0
BAND = 0.05


def _hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def volume(z, area, h):
    """Integral from the first knot, including Rust Basin's constant tails."""
    levels = np.asarray(z, dtype=float)
    values = np.asarray(area, dtype=float)
    if h <= levels[0]:
        return float(values[0] * (h - levels[0]))
    u = np.r_[levels[levels < h], h]
    a = np.interp(u, levels, values)
    return float(np.sum(np.diff(u) * (a[1:] + a[:-1]) * 0.5))


def _paths(bed, start, travel):
    """Least crest or least travel time. Diagonal corner contact is dry."""
    cols = bed.shape[1] + 2
    z = np.pad(bed, 1, constant_values=np.inf).ravel()
    cost = np.full(z.shape, np.inf)
    speeds = np.zeros_like(z)
    if travel:
        speeds = np.sqrt(9.80665 * np.maximum(0.0, MHW - z))
    heap = []
    for r, c in start:
        k = (r + 1) * cols + c + 1
        cost[k] = 0.0 if travel else z[k]
        heapq.heappush(heap, (cost[k], k))
    while heap:
        d, i = heapq.heappop(heap)
        if d != cost[i]:
            continue
        for j in (i - 1, i + 1, i - cols, i + cols):
            if travel:
                if speeds[j] == 0.0:
                    continue
                candidate = d + 0.5 * CELL * (1 / speeds[i] + 1 / speeds[j])
            else:
                candidate = max(d, z[j])
            if candidate < cost[j]:
                cost[j] = candidate
                heapq.heappush(heap, (candidate, j))
    return cost.reshape(-1, cols)[1:-1, 1:-1]


def _shape(activate, weight, stage):
    """Smooth each activation without changing its integrated high-water volume."""
    a = np.asarray(activate, dtype=float)
    w = np.asarray(weight, dtype=float)
    valid = np.isfinite(a) & (w > 0)
    if not valid.any():
        raise ValueError("no accessible cells")
    a, w = a[valid], w[valid]
    origin = math.floor(a.min() / BAND)
    u = a / BAND - origin
    low = np.floor(u).astype(int)
    frac = u - low
    step = np.bincount(low, w * (1 - frac), minlength=low.max() + 2)
    step += np.bincount(low + 1, w * frac, minlength=len(step))
    level = (np.arange(len(step) + 1) + origin - 0.5) * BAND
    area = np.maximum(1.0, np.r_[0.0, np.cumsum(step)])
    # Preserve all reference levels during compression.
    refs = [s for s in (0.0, MLLW, MTL, MHW, stage) if s > level[0]]
    z = np.unique(np.r_[level, refs])
    y = np.interp(z, level, area)
    keep = {0, len(z) - 1, *(int(np.searchsorted(z, s)) for s in refs)}
    todo = list(zip(sorted(keep)[:-1], sorted(keep)[1:], strict=True))
    while todo:
        i, j = todo.pop()
        if j <= i + 1:
            continue
        error = np.abs(y[i:j] - np.interp(z[i:j], z[[i, j]], y[[i, j]]))
        k = int(np.argmax(error))
        if error[k] > 0.001 * y[-1]:
            keep.add(i + k)
            todo.extend(((i, i + k), (i + k, j)))
    index = sorted(keep)
    diff = abs(y - np.interp(z, z[index], y[index]))
    return z[index], y[index], float(diff.max() / y[-1])


def _inventory(z, area, stage, target):
    """Scale deep thickness only. Reject any nonpositive storage transform."""
    raw = volume(z, area, stage)
    for floor in (0.0, MLLW):
        if z[0] >= floor or stage < floor:
            continue
        deep = volume(z, area, floor)
        scale = (target - raw + deep) / deep
        if not (math.isfinite(scale) and scale > 0):
            continue
        result = np.where(z < floor, floor + scale * (z - floor), z)
        if not np.all(np.diff(result) > 0):
            continue
        matched = volume(result, area, stage)
        if not math.isclose(matched, target, rel_tol=1e-10):
            raise ValueError("water inventory discrepancy")
        return result, {
            "anchor_m": floor,
            "depth_scale": float(scale),
            "natural_m3": raw,
            "target_m3": target,
            "matched_m3": matched,
        }
    raise ValueError("cannot preserve both the tide and original inventory")


@lru_cache(maxsize=2)
def _terrain(root, openings):
    path = root / "input"
    dem, grid = path / "dem.zip", path / "extract.zip"
    if _hash(dem) != DEM or _hash(grid) != GEOM:
        raise ValueError("unrecognized archived terrain or network")
    shape = root / "src" / REGION
    footprint = json.loads(shape.read_text())["pools"][POOL]
    transform = Transformer.from_crs(4326, 26910, always_xy=True).transform
    rings = [np.column_stack(transform(*np.asarray(r).T)) for r in footprint["outline"]]
    points = np.vstack(rings)
    with rasterio.open("zip://" + str(dem) + "!dem_delta_10m_20250312.tif") as src:
        if src.crs.to_epsg() != 26910 or src.res != (CELL, CELL):
            raise ValueError("expected projected 10 m DEM")
        win = (
            from_bounds(
                *(points.min(0) - 20), *(points.max(0) + 20), transform=src.transform
            )
            .round_offsets()
            .round_lengths()
        )
        aff = src.window_transform(win)
        z = src.read(1, window=win, masked=True).astype(float).filled(np.nan)
    mask = np.zeros(z.shape, dtype=bool)
    for r in rings:
        polygon = {"type": "Polygon", "coordinates": [r.tolist()]}
        mask ^= rasterize(
            [(polygon, 1)], out_shape=z.shape, transform=aff, dtype="uint8"
        ).astype(bool)
    mapped = float(footprint["area_m2"])
    wet = mask & np.isfinite(z) & (np.abs(z) < 200)
    if not (
        0.90 <= mask.sum() * CELL**2 / mapped <= 1.10 and wet.sum() >= 0.95 * mask.sum()
    ):
        raise ValueError("inadequate mapped water or terrain coverage")
    # Retain each cell's share. Excluded and unmeasured cells have no active area.
    m2 = mapped / int(mask.sum())
    z = np.where(wet, z, np.inf)
    with zipfile.ZipFile(grid) as f:
        g = json.loads(f.read("geometry.json"))
    by_id = {n["id"]: transform(n["lon"], n["lat"]) for n in g["nodes"]}
    rr, cc = np.where(z < MLLW)
    if not len(rr):
        raise ValueError("no low-water opening candidates")
    x, y = aff * (cc + 0.5, rr + 0.5)
    found = []
    seeds = []
    for node in openings:
        u, v = by_id[node]
        dist = np.hypot(x - u, y - v)
        i = int(np.argmin(dist))
        if dist[i] > 1500:
            raise ValueError(f"opening {node} is outside the supported pool footprint")
        seeds.append((int(rr[i]), int(cc[i])))
        found.append(
            {"node": node, "offset_m": float(dist[i]), "bed_m": float(z[seeds[-1]])}
        )
    if not seeds:
        raise ValueError("missing pool openings")
    report = {
        "pool": POOL,
        "outline_sha256": _hash(shape),
        "dem_sha256": DEM,
        "geometry_sha256": GEOM,
        "source": footprint["source"],
        "mapped_m2": mapped,
        "mask_cells": int(mask.sum()),
        "valid_cells": int(wet.sum()),
        "openings": found,
    }
    return z, seeds, m2, report


def _fringe(level, area, original_z, original_a, mapped):
    """Restore only the historical inundation beyond the open-water footprint."""
    z = np.asarray(original_z, dtype=float)
    a = np.asarray(original_a, dtype=float)
    if np.any(np.diff(a) < 0) or not a[0] < mapped < a[-1]:
        raise ValueError("the proposed open-water footprint must lie within the basin")
    # The area added is zero below the crossover and continuous at it.
    cross = float(np.interp(mapped, a, z))
    knots = np.unique(np.r_[level, z[z > cross], cross])
    combined = np.interp(knots, level, area) + np.maximum(
        0.0, np.interp(knots, z, a) - mapped
    )
    return knots, combined, cross


def apply(net, h, arm, root, *, screen=False):
    """Modify just the existing pool area curve and return a serializable receipt."""
    if arm not in ("direct", "connected", "travel", "fringe"):
        raise ValueError(arm)
    (p,) = [j for j, name in enumerate(net.pool_names) if name.lower() == POOL]
    (original_z, original_a), openings, external = net.pools[p]
    nodes = tuple(int(net.node_ids[o[0]]) for o in openings)
    z, seeds, m2, detail = _terrain(Path(root), nodes)
    info = dict(detail, arm=arm)
    active = z if arm == "direct" else _paths(z, seeds, False)
    weight = np.full(z.shape, m2)
    if arm == "travel":
        # In-phase M2 component only. This is a storage proxy, not routed delay.
        seconds = _paths(z, seeds, True)
        eligible = seconds < PERIOD / 4
        weight.fill(0.0)
        weight[eligible] = m2 * np.cos(2 * np.pi * seconds[eligible] / PERIOD)
        info["travel_seconds_p50_p95"] = np.percentile(
            seconds[eligible], [50, 95]
        ).tolist()
        info["high_water_reachable"] = int(eligible.sum())
    stage = float(h.initial[2][p][0])
    before = volume(original_z, original_a, stage)
    if before <= 0:
        raise ValueError("pool lacks an initial water inventory")
    level, area, error = _shape(active, weight, stage)
    if arm in ("direct", "connected", "travel", "fringe"):
        level, area, cross = _fringe(
            level, area, original_z, original_a, info["mapped_m2"]
        )
        info["fringe_starts_m"] = cross
    if screen:
        adjusted, balance = _inventory(level, area, stage, before)
    else:
        from ramp import effective_storage

        adjusted, area, balance = effective_storage(
            level, area, stage, before, original_z[0]
        )
    if np.any(np.diff(area) < 0) or np.any(area <= 0):
        raise ValueError("invalid storage curve")
    info.update(balance)
    info.update(
        stage_m=stage,
        max_area_error_fraction=error,
        connected_cells=int(np.isfinite(active).sum()),
        max_area_m2=float(area[-1]),
        levels_m=adjusted.tolist(),
        areas_m2=area.tolist(),
        initial_levels_m=np.asarray(original_z).tolist(),
        initial_areas_m2=np.asarray(original_a).tolist(),
    )
    for label, zz, aa in (("old", original_z, original_a), ("new", adjusted, area)):
        info[label + "_prism_m3"] = volume(zz, aa, MHW) - volume(zz, aa, MLLW)
    net.pools[p] = ((adjusted.tolist(), area.tolist()), openings, external)
    return info
