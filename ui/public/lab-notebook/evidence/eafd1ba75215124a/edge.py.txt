"""Reserve a connected wet pool area before sampling the two marginal channels."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import shapely as sh
from forms import CHANNELS, LEGACY, section
from replay import digest
from scipy.ndimage import distance_transform_edt, label
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from surveys import landscape, positions
from terrain import DEM, LINES, UTM

TRIALS = {"cost": (0.0, True), "distance": (0.0, False), "higher_edge": (0.5, True)}


def reserve(wet, inside, depth, target, width, nominal, weighted):
    """Track a four-connected path through water. Dry pixels have no graph nodes."""
    core = inside & wet & (distance_transform_edt(wet) * 10 >= width)
    components, n = label(core)
    if not n:
        raise ValueError("No broad pool interior")
    seed = components == 1 + np.argmax(np.bincount(components.ravel())[1:])
    n = len(depth[wet])
    if seed.sum() > target or n < target:
        raise ValueError("Area unsupported")
    ids = np.full_like(wet, -1, dtype=np.int32)
    ids[wet] = np.arange(n)
    links = np.column_stack(
        (
            np.stack((ids[:-1].ravel(), ids[1:].ravel())),
            np.stack((ids[:, :-1].ravel(), ids[:, 1:].ravel())),
        )
    )
    a, b = links[:, np.all(links >= 0, axis=0)]
    cost = 1.0 + (depth[wet] / nominal) ** (5.0 / 3.0) * float(weighted)
    matrix = coo_matrix((0.5 * (cost[a] + cost[b]), (a, b)), shape=(n, n)).tocsr()
    dst = dijkstra(matrix, directed=False, indices=ids[seed], min_only=True)
    ranked = np.argsort(dst, kind="stable")[:target]
    if not np.isfinite(dst[ranked]).all():
        raise ValueError("Insufficient connected area")
    pool = np.zeros_like(wet)
    pool.flat[np.flatnonzero(wet)[ranked]] = True
    assert label(pool)[1] == 1
    return pool, seed


SURVEY = (
    Path(__file__).resolve().parents[3]
    / "regions/sf-bay-delta/bathymetry/franks_tract.json"
)
ALTERNATES = {"sound": (0.0, True), "sound_floor": (0.0, True), "first": (0.0, True)}


def soundings(x, y, z, rows, cols):
    src = json.loads(SURVEY.read_bytes())
    lon, lat, bed, n = np.asarray(src["bins"]).T
    assert int(n.sum()) == src["soundings"]
    xy = UTM(lon, lat)
    radius = src["bin_m"] / 2.0
    iy, ix = positions(x, y, *xy)
    delta = z[iy, ix] - bed
    good = np.abs(z[iy, ix]) < 200
    tree = cKDTree(np.column_stack(xy))
    heard = np.zeros_like(z, dtype=bool)
    heard[rows, cols] = tree.query(np.column_stack((x[cols], y[rows])))[0] <= radius
    report = {
        "sha256": digest(SURVEY),
        "sounded_bins": len(n),
        "soundings": src["soundings"],
        "radius_m": radius,
        "wet_bin_depth_m": float(-bed[bed < 0].mean()),
        "matched": int(good.sum()),
        "bias_m": float(delta[good].mean()),
        "mae_m": float(np.abs(delta[good]).mean()),
        "p90_abs_m": float(np.quantile(np.abs(delta[good]), 0.90)),
    }
    return heard, report


def hits(n, ch, lines, dist, candidate, ids, points, rows, cols, wet):
    line = lines[n]
    selected = ids[0][(candidate == n) & (dist <= ch[n]["width_m"] / 2)]
    t = sh.line_locate_point(line, points[selected], normalized=True)
    iy, ix = rows[selected], cols[selected]
    sample = wet[iy, ix] & (t > 0.0) & (t < 1.0)
    return t, iy, ix, sample


def cap(section0, area):
    """Limit protected area to actual wet pixels with surveyed shallow support."""
    s = section0.copy()
    if s["active"]:
        f = min(s["area"][0], 100 * s["shallow_n"] / area)
        s["area"] = [f, 1 - f]
        d = np.asarray(s["sample_depth_m"])
        s["relative_depth"] = (d / (s["area"] @ d)).tolist()
    return s


def make(inputs, extra=False, targets=None):
    x, y, z, ch, p, _, lines, mapped, origin, sha = landscape(inputs)
    with ZipFile(inputs / "extract.zip") as f:
        nodes = json.loads(f.read("geometry.json"))["nodes"]
    pts = [UTM(e["lon"], e["lat"]) for e in nodes if e["id"] in p["nodes"]]
    hull = sh.MultiPoint(pts).convex_hull
    inside = sh.contains_xy(hull, x[None, :], y[:, None])
    assert len(pts) == len(p["nodes"])
    width = max(ch[n]["width_m"] for n in CHANNELS)
    old = json.loads(LEGACY.read_bytes())
    sizes = {
        n: {
            int(v["cells"])
            for d in old.values()
            for v in d["runs"]["7"]["geometry"]
            if v["id"] == n
        }
        for n in CHANNELS
    }
    grid = positions(x, y, *origin)
    checked = json.loads((LEGACY.parent / "survey.json").read_bytes())
    assert sha == checked["water"]
    receipt = {
        "terrain_sha256": DEM,
        "paths_sha256": LINES,
        "water_sha256": sha,
        "reference_sha256": digest(LEGACY),
        "bottom_m": p["bottom_m"],
        "opening_ids": p["nodes"],
        "area_m2": p["area_m2"],
        "core_width_m": width,
    }
    rows, cols = np.nonzero(mapped & (np.abs(z) < 200) & (z < 0.5))
    points = sh.points(x[cols], y[rows])
    tree = sh.STRtree(list(lines.values()))
    ids, dist = tree.query_nearest(
        points, max_distance=width / 2, return_distance=True, all_matches=False
    )
    candidate = np.array(list(lines))[ids[1]]
    if extra:
        heard, receipt["soundings"] = soundings(x, y, z, rows, cols)
    profiles = {} if extra else {"limited": {}}
    audit = {}
    maps = {}
    trials = (
        {key: (0.0, True) for key in targets}
        if targets
        else ALTERNATES
        if extra
        else TRIALS
    )
    for name, (level, cost) in trials.items():
        effective = targets[name] if targets else p["area_m2"]
        connected, _ = label(mapped & (z < level) & (np.abs(z) < 200))
        home = connected[grid]
        if home == 0:
            raise ValueError("Dry junction")
        wet = connected == home
        depth = level - z.astype(float)
        edge = level - p["bottom_m"]
        if name in ("sound", "sound_floor"):
            pool = seed = heard & wet
        else:
            allowed = wet.copy()
            if name.startswith("first"):
                for n in CHANNELS:
                    _, iy, ix, valid = hits(
                        n, ch, lines, dist, candidate, ids, points, rows, cols, wet
                    )
                    allowed[iy[valid], ix[valid]] = False
            pool, seed = reserve(
                allowed, inside, depth, round(effective / 100), width, edge, cost
            )
        profile = profiles[name] = {}
        nominal = effective * edge
        measured = float(depth[pool].sum() * 100)
        rec = audit[name] = {
            "level": level,
            "target_m3": nominal,
            "measured_m3": measured,
            "ratio": measured / nominal,
            "outside_hull_m2": 100 * int((pool & ~inside).sum()),
            "reserved_m2": 100 * int(pool.sum()),
            "initial_m2": 100 * int(seed.sum()),
            "frame": bool(np.any(pool[[0, -1], :]) or np.any(pool[:, [0, -1]])),
            "branches": {},
        }
        if name == "sound_floor":
            edge = receipt["soundings"]["wet_bin_depth_m"]
        support = np.zeros_like(pool, dtype=np.uint8)
        for n in CHANNELS:
            (count,) = sizes[n]
            t, iy, ix, sample = hits(
                n, ch, lines, dist, candidate, ids, points, rows, cols, wet
            )
            use = sample & ~pool[iy, ix]
            d = depth[iy[use], ix[use]]
            cell = np.floor(t[use] * count).astype(int)
            area = (ch[n]["end_m"] - ch[n]["start_m"]) * ch[n]["width_m"]
            profile[n] = [section(d[cell == j], edge) for j in range(count)]
            if name == "cost":
                profiles["limited"][n] = [cap(s, area / count) for s in profile[n]]
            report = {
                "nominal_m2": area,
                "candidate_m2": 100 * int(sample.sum()),
                "exclusive_m2": 100 * int(use.sum()),
                "exclusive_m3": float(100 * d.sum()),
                "shallow_m2": 100 * int((d <= edge).sum()),
                "coverage": 100 * int(use.sum()) / area,
                "active_cells": sum(s["active"] for s in profile[n]),
                "cells": count,
                "zero_cells": sum(s["samples"] == 0 for s in profile[n]),
            }
            rec["branches"][str(n)] = report
            assert not np.any(support[iy[use], ix[use]])
            support[iy[use], ix[use]] = np.where(d <= edge, 1, 2)
        assert not np.any((support > 0) & pool)
        maps[name] = (pool, seed, support)
    return {"receipt": receipt, "profiles": profiles, "audit": audit}, (
        x,
        y,
        mapped,
        pts,
        lines,
        maps,
    )


if __name__ == "__main__":
    extra = sys.argv[3:] == ["survey"]
    result, _ = make(Path(sys.argv[1]), extra)
    if extra:
        print(result["receipt"]["soundings"])
        assert (
            json.loads(json.dumps(result["profiles"]["first"]))
            == json.loads(
                (
                    LEGACY.parent.parent / "delta_franks_shelf_20261230/geometry.json"
                ).read_bytes()
            )["profiles"]["zero"]
        )
    (Path(sys.argv[2]) / ("soundings.json" if extra else "geometry.json")).write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    print(json.dumps(result["audit"], indent=2))
