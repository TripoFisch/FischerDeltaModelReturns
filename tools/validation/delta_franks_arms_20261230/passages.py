"""Locate a pair of wet passages and assign both within one channel and storage budget."""

import itertools
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import shapely as sh
from edge import reserve
from forms import LEGACY
from replay import digest
from routes import trace
from scipy.ndimage import label
from surveys import landscape, positions
from terrain import DEM, LINES, UTM
from width import FLOOR, GOAL, grow

OLD = Path(__file__).resolve().parents[1] / "delta_franks_width_20261230"
WIDTH = json.loads((OLD / "geometry.json").read_bytes())
RIVER = WIDTH["tables"]["264"]


def fork(data):
    x, y, z, ch, _, _, lines, mapped, _, _ = data
    wet = (z < 0) & (np.abs(z) < 200) & mapped
    main = json.loads((OLD / "deep.json").read_bytes())["routes"]["264"]
    ref = lines[264]
    coordinates = np.asarray(list(zip(main["rows"], main["cols"], strict=True)))
    iy, ix = np.nonzero(wet)
    points = sh.points(x[ix], y[iy])
    near = sh.distance(points, ref) <= ch[264]["width_m"]
    j = iy[near]
    i = ix[near]
    at = ref.length * RIVER[7]["station"]
    via = ref.interpolate(at)
    tangent = np.asarray(ref.interpolate(at + 30).coords[0]) - np.asarray(
        ref.interpolate(at - 30).coords[0]
    )
    tangent = tangent / np.linalg.norm(tangent)
    rot = np.stack((x[i] - via.x, y[j] - via.y), axis=1) @ np.array(
        [[tangent[0], -tangent[1]], [tangent[1], tangent[0]]]
    )
    # A 40 m-wide transverse cut forces the path to pass close to the mapped midpoint.
    keep = (np.abs(rot[:, 0]) > 20.0) | (np.abs(rot[:, 1]) <= 50.0)
    depth = np.zeros_like(z, dtype=float)
    depth[j[keep], i[keep]] = -z[j[keep], i[keep]]
    v, w = trace(depth, tuple(coordinates[0]), tuple(coordinates[-1]), "deep")
    other = np.stack((v, w), axis=1)
    index = {tuple(c): k for k, c in enumerate(other)}
    common = [
        (k, index[tuple(c)]) for k, c in enumerate(coordinates) if tuple(c) in index
    ]
    left, right = max(itertools.pairwise(common), key=lambda v: v[1][0] - v[0][0])
    a = coordinates[left[0] : right[0] + 1]
    b = other[left[1] : right[1] + 1]

    def line(rc):
        return sh.LineString(np.column_stack((x[rc[:, 1]], y[rc[:, 0]])))

    deep, arm = line(a), line(b)
    loop = sh.Polygon(list(deep.coords) + list(arm.coords)[::-1])
    if not loop.is_valid:
        raise ValueError("Routes intersect")
    mask = sh.contains_xy(loop, x[None, :], y[:, None])
    dry = mask & (z >= 0.0) & (z < 200)
    if dry.sum() == 0:
        raise ValueError("No island")
    info = {
        "loop_area_m2": loop.area,
        "dry_m2": int(dry.sum()) * 100,
        "deep_length_m": deep.length,
        "secondary_length_m": arm.length,
        "main": a.tolist(),
        "outer": b.tolist(),
        "depths": [
            {
                "min_m": float(-z[r[:, 0], r[:, 1]].max()),
                "mean_m": float(-z[r[:, 0], r[:, 1]].mean()),
            }
            for r in (a, b)
        ],
        "full_length_m": line(coordinates).length,
    }
    start = line(coordinates[: left[0] + 1]).length
    info["begin_fraction"] = start / info["full_length_m"]
    info["end_fraction"] = (start + deep.length) / info["full_length_m"]
    return line(coordinates), deep, arm, info


def classify(north, south, need):
    """Physical areas are limited by the section budget. Unresolved area keeps its original bed."""
    pair = len(north) >= 10 and len(south) >= 10
    result = {
        "samples": len(north) + len(south),
        "active": pair,
        "shallow_n": len(north),
        "target_m2": float(need),
        "areas_m2": [100 * len(north), 100 * len(south)],
        "volumes_m3": [float(100 * np.sum(t)) for t in (north, south)],
    }
    if not pair:
        return {**result, "area": [0.0, 1.0], "relative_depth": [1.0, 1.0]}
    f = float(len(north) / max(result["samples"], need / 100.0))
    d = np.array([north.mean(), south.mean()])
    return {
        **result,
        "area": [f, 1.0 - f],
        "sample_depth_m": d.tolist(),
        "relative_depth": (d / ([f, 1.0 - f] @ d)).tolist(),
    }


def sample(inputs, w):
    from width import main

    previous, (_, _, _, _, _, scenarios, _, _) = main(inputs, w)
    assert json.loads(json.dumps(previous)) == WIDTH
    agreed = scenarios["agree"]
    locked = (agreed > 0) & (agreed < 64)
    data = landscape(inputs)
    x, y, z, ch, p, _, lines, mapped, origin, sha = data
    z = z.astype(float)
    branch, _, north, info = fork(data)
    with ZipFile(inputs / "extract.zip") as f:
        nodes = json.loads(f.read("geometry.json"))["nodes"]
    pts = [UTM(n["lon"], n["lat"]) for n in nodes if n["id"] in p["nodes"]]
    inside = sh.contains_xy(sh.MultiPoint(pts).convex_hull, x[None, :], y[:, None])
    wet = (z < 0) & (np.abs(z) < 200)
    i, j = np.nonzero(wet)
    # A single nearest-route query also excludes 265, 268 and neighboring reaches.
    lines = dict(lines)
    lines[264] = branch
    lines[-1] = north
    tree = sh.STRtree(list(lines.values()))
    arr = sh.points(x[j], y[i])
    idx, d = tree.query_nearest(
        arr, max_distance=125, all_matches=False, return_distance=True
    )
    hit = np.array(list(lines))[idx[1]]
    pos = {}
    for value in (-1, 264):
        pick = idx[0][hit == value]
        f = sh.line_locate_point(lines[value], arr[pick], normalized=True)
        ok = (f > 0.0) & (f < 1.0)
        if value == -1:
            f = info["begin_fraction"] + f * (
                info["end_fraction"] - info["begin_fraction"]
            )
        pos[value] = i[pick[ok]], j[pick[ok]], f[ok], d[hit == value][ok]
    out = {
        "fork": info,
        "survey_sha": digest(OLD / "geometry.json"),
        "water": sha,
        "dem": DEM,
        "geometry": LINES,
        "base": digest(LEGACY),
        "profiles": {},
    }
    display = {}
    for name, land in (("mapped", wet & mapped), ("terrain", wet)):
        components, _ = label(land)
        root = components[positions(x, y, *origin)]
        if not root:
            raise ValueError("Dry source")
        water = (components == root) & ~locked

        def fill(wet_area, region=inside):
            return reserve(
                wet_area, region, -z, round(GOAL / 100), ch[121]["width_m"], FLOOR, True
            )[0]

        for priority in ("channel", "pool"):
            tag = name + "_" + priority
            first = priority == "pool"
            owned = np.zeros_like(z, dtype=np.uint8)
            pool = fill(water) if first else np.zeros_like(wet)
            cells = []
            for k, c in enumerate(RIVER):
                top = c["elevations"]["zero"]["top_m"]
                need = c["length_m"] * top
                total = round(need / 100)
                choices = []
                for val in (-1, 264):
                    yy, xx, q, dist = pos[val]
                    valid = (
                        (np.floor(q * len(RIVER)) == k)
                        & (dist <= top / 2)
                        & water[yy, xx]
                        & ~pool[yy, xx]
                    )
                    subset = grow(yy, xx, dist, valid, total)
                    choices.append((yy[subset], xx[subset]))
                counts = np.array([len(y0) for y0, x0 in choices])
                if counts.sum() > total:
                    a = round(total * counts[0] / counts.sum())
                    counts = np.array([a, total - a])
                depths = []
                for side, ((y0, x0), num) in enumerate(
                    zip(choices, counts, strict=True)
                ):
                    m = y0[:num], x0[:num]
                    assert not owned[m].any()
                    owned[m] = 1 + side
                    depths.append(-z[m])
                cells.append(classify(*depths, need))
            if not first:
                pool = fill(water & (owned == 0))
            assert not np.any((owned > 0) & (pool | locked)) and not np.any(
                locked & pool
            )
            result = {
                "cells": cells,
                "reserved_121_m2": int(locked.sum()) * 100,
                "area_ratio": sum(sum(c["areas_m2"]) for c in cells)
                / sum(v["target_m2"] for v in cells),
                "volume_ratio": sum(sum(c["volumes_m3"]) for c in cells)
                / sum(
                    c["length_m"] * c["elevations"]["zero"]["section_m2"] for c in RIVER
                ),
                "pool_volume_m3": float(-100 * z[pool].sum()),
                "pool_area_m2": int(pool.sum()) * 100,
            }
            out["profiles"][tag] = result
            display[tag] = owned, pool
    return out, display


if __name__ == "__main__":
    result, _ = sample(*map(Path, sys.argv[1:3]))
    (Path(sys.argv[3]) / "passages.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for kind, v in result["profiles"].items():
        print(kind, {k: r for k, r in v.items() if k != "cells"})
        print(
            [
                (
                    i + 1,
                    t["areas_m2"],
                    np.round(t.get("sample_depth_m", []), 2).tolist(),
                )
                for i, t in enumerate(v["cells"])
                if t["active"]
            ]
        )
