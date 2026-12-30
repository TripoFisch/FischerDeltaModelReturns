"""Two-arm field geometry. Measure first, with no gauge discharge in this module."""

import json
import sys
from heapq import heappop, heappush
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, label
from shapely import LineString, Point
from terrain import connected, prepare


def nearest(mask, distances, limit=110.0):
    i, j = np.unravel_index(np.argmin(np.where(mask, distances, np.inf)), mask.shape)
    if not mask[i, j] or distances[i, j] > limit:
        raise ValueError("Unsupported endpoint")
    return i, j


def route(mask, clearance, start, end):
    """Eight neighbors with no cutting diagonally across dry land."""
    if not mask[start] or not mask[end]:
        raise ValueError("Dry endpoint")
    cost = 1.0 + (20.0 / np.maximum(clearance, 5)) ** 2
    distance = {start: 0}
    queue = [(0.0, start)]
    prev = {}
    while queue:
        s, p = heappop(queue)
        if p == end:
            reverse = [p]
            while reverse[-1] != start:
                reverse.append(prev[reverse[-1]])
            return np.asarray(reverse[::-1])
        if s > distance[p]:
            continue
        i, j = p
        for di, dj in (
            (1, 0),
            (-1, 0),
            (0, 1),
            (0, -1),
            (1, 1),
            (-1, 1),
            (1, -1),
            (-1, -1),
        ):
            a, b = i + di, j + dj
            if not 0 <= a < mask.shape[0] or not 0 <= b < mask.shape[1]:
                continue
            if not mask[a, b] or not mask[i, b] or not mask[a, j]:
                continue
            value = s + (0.5 * (cost[p] + cost[a, b])) * (2**0.5 if di and dj else 1)
            if value < distance.get((a, b), np.inf):
                distance[(a, b)] = value
                prev[(a, b)] = p
                heappush(queue, (value, (a, b)))
    raise ValueError("Unconnected route")


def section(line, frac, grid, water, terrain):
    x, y = grid
    d = line.length * frac
    xy = np.asarray(line.interpolate(d).coords[0])
    axis = np.asarray(line.interpolate(d + 60).coords[0]) - np.asarray(
        line.interpolate(d - 60).coords[0]
    )
    perp = np.array([-axis[1], axis[0]]) / np.linalg.norm(axis)
    offset = np.arange(-500, 501, 5)
    pts = xy + offset[:, None] * perp
    i = np.rint((y[0] - pts[:, 1]) / 10).astype(int)
    j = np.rint((pts[:, 0] - x[0]) / 10).astype(int)
    eligible = water[i, j]
    tags, _ = label(eligible)
    center = tags[len(tags) // 2]
    if not center or center in (tags[0], tags[-1]):
        raise ValueError("Unresolved or clipped section")
    sel = tags == center
    depth = terrain[i, j][sel]
    assert np.all(depth > 0)
    return {
        "width_m": int(sel.sum() * 5),
        "area_m2": float(depth.sum() * 5),
        "mean_depth_m": float(depth.mean()),
        "endpoints": pts[sel][[0, -1]].tolist(),
    }


def geometry(info, name, datum):
    x, y, axes, stations, masks, _meta, z = info
    wet, _ = connected(masks[name], x, y, stations["USGS"])
    start, end = np.array(axes[172].coords)[[0, -1]]
    outer = np.array(axes[27].coords[-2])
    u = (end - start) / np.linalg.norm(end - start)
    xx, yy = np.meshgrid(x, y)
    s = (xx - start[0]) * u[0] + (yy - start[1]) * u[1]
    n = (yy - start[1]) * u[0] - (xx - start[0]) * u[1]
    labels, _ = label(~wet, structure=np.ones((3, 3)))
    island_id = labels[nearest(~wet, np.hypot(s - 940, n - 155), 20)]
    main = labels == island_id
    assert 1000 < main.sum() < 3000
    split_s = 0.8 * np.min(s[main])
    cut = np.median(s[main])
    center = np.median(n[main])
    band = np.abs(s - cut) <= 15
    width = distance_transform_edt(wet) * 10
    # Select a center cell just before the two sides separate.
    split = nearest(wet & (np.abs(s - split_s) < 7) & (np.abs(n) < 100), -width)
    up = nearest(wet, np.hypot(xx - start[0], yy - start[1]))
    east = nearest(wet, np.hypot(xx - end[0], yy - end[1]))
    west = nearest(wet, np.hypot(xx - outer[0], yy - outer[1]))
    out = {}
    paths = {}
    for key, a, b, supported in (
        ("approach", up, split, wet),
        ("east", split, east, wet & ~(band & (n > center))),
        ("west", split, west, wet & ~(band & (n < center))),
    ):
        steps = route(supported, width, a, b)
        paths[key] = steps
    east_track, west_track = paths["east"], paths["west"]
    junction = 0
    for a, b in zip(east_track, west_track):
        if not np.array_equal(a, b):
            break
        junction += 1
    if junction < 1:
        raise ValueError("Missing common split")
    paths["approach"] = np.vstack((paths["approach"], east_track[1:junction]))
    paths["east"] = east_track[junction - 1 :]
    paths["west"] = west_track[junction - 1 :]
    for key, steps in paths.items():
        r, c = steps.T
        path = LineString(np.column_stack((x[c], y[r])))
        paths[key] = set(zip(r, c, strict=True))
        # The raw cell path biases diagonal lengths. Apply only a half-cell simplification.
        smooth = path.simplify(5)
        samples = [
            section(path, f, (x, y), wet, datum - z) for f in (1 / 3, 0.5, 2 / 3)
        ]
        out[key] = {
            "length_m": smooth.length,
            "raw_length_m": path.length,
            "width_m": float(np.median([v["width_m"] for v in samples])),
            "area_m2": float(np.median([v["area_m2"] for v in samples])),
            "sections": samples,
            "trace": np.round(np.asarray(smooth.coords), 1).tolist(),
            "mapped_fraction": float(masks["mapped"][r, c].mean()),
        }
    overlap = paths["east"] & paths["west"]
    if len(overlap) != 1:
        raise ValueError("Duplicated branch area")
    river = LineString(list(axes[30].coords)[1:-1])
    mouth = Point(out["west"]["trace"][-1])
    fraction = river.project(mouth, normalized=True)
    if not 0 < fraction < 1:
        raise ValueError("Mouth outside adjacent channel")
    return {
        "paths": out,
        "west_fraction_30": fraction,
        "west_projection_gap_m": river.distance(mouth),
        "island_m2": int(main.sum() * 100),
        "shared_arm_cells": len(overlap),
        "split_s_m": split_s,
        "midpoint_s_m": cut,
        "axis": axes[172].length,
        "east_offset_m": Point(end).distance(Point(out["east"]["trace"][-1])),
        "west_offset_m": Point(outer).distance(Point(out["west"]["trace"][-1])),
        "elevation_m": datum,
    }


def run(inputs, turner, out):
    info = prepare(inputs, turner)
    g = {
        name: geometry(info, name, level)
        for name, level in (("dem_zero", 0.0), ("dem_half", 0.5))
    }
    for key, v in g.items():
        print(key, v["shared_arm_cells"], v["east_offset_m"], v["west_offset_m"])
        for k, p in v["paths"].items():
            print(
                k,
                round(p["length_m"], 2),
                p["width_m"],
                round(p["area_m2"], 1),
                round(p["mapped_fraction"], 3),
                [s["width_m"] for s in p["sections"]],
            )
    out.write_text(json.dumps(g, indent=2) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]))
