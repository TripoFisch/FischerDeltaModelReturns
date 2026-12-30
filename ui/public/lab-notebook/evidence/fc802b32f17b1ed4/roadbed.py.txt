"""Geometric area inversion on the one-metre terrain cache."""

import json
import math
import sys
from pathlib import Path

import numpy as np
from development import OLD
from fetch import digest
from identity import D, verify, write
from paired import combined
from pyproj import Transformer
from rasterio.transform import Affine
from sections import FT


def profile(aff, image, anchor, offset, angle):
    east, north = anchor
    theta = math.radians(angle)
    x = np.arange(-1400, 1400, 1.0) + 0.5
    col, row = ~aff * (east + x * math.cos(theta), north - offset + x * math.sin(theta))
    assert (
        min(col) >= 0
        and min(row) >= 0
        and max(col) < image.shape[1]
        and max(row) < image.shape[0]
    )
    z = image[np.floor(row).astype(int), np.floor(col).astype(int)].astype(float)
    return x, z


def invert(z, area):
    # Exact piecewise inversion in a profile of 1 m strips.
    b = np.sort(z)
    a = np.arange(1, b.size + 1)
    levels = (area + np.cumsum(b)) / a
    feasible = levels > b
    assert np.any(feasible)
    y = levels[feasible][-1]
    assert abs(np.maximum(y - z, 0).sum() - area) < 1.0e-6
    wet = z < y
    return {
        "width": int(wet.sum()),
        "edge": bool(wet[0] or wet[-1]),
        "terrain_level": float(y),
    }


def run(cache, terrain, out):
    verify(cache)
    manifest = D.parent / "delta_flood_drainage_20261230/survey.json"
    station = D.parent / "delta_flood_lift_20261230/sources.json"
    expected = json.loads(manifest.read_bytes())["sha256"]["bare.npz"]
    assert expected == digest(terrain / "bare.npz")
    point = json.loads(station.read_bytes())["1998"]["station"]
    with np.load(terrain / "bare.npz") as a:
        image = a["z"]
        aff = Affine(*a["affine"][:6])
        assert int(a["epsg"]) == 26910 and (aff.a, aff.e) == (1.0, -1.0)
    anchor = Transformer.from_crs(4326, 26910, always_xy=True).transform(*point)
    later = combined(cache)
    biggest = max(
        (v for v in later.values() if v["components"] == 1), key=lambda r: r["flow"]
    )
    first = min(r["flow"] for r in later.values() if r["components"] == 2)
    width = biggest["width"]
    floor = 3.89 - biggest["area"] / width
    # Angles and shifts are explicit sensitivity scenarios, never optimized.
    scenarios = {
        "nominal": (0, None, False),
        "center": (0, None, True),
        "incised": (0, 0, False),
        "shift_west": (0, -100, False),
        "shift_east": (0, 100, False),
        "incised_center": (0, 0, True),
        "angle_cw": (-10, None, False),
        "angle_ccw": (10, None, False),
        "incised_cw": (-10, 0, False),
        "incised_ccw": (10, 0, False),
    }
    records = {}
    for key, r in OLD.items():
        distance = r["distance"]
        supported = distance not in ("", None)
        if supported:
            assert r["distance_unit"] == "ft" and r["direction"] == "Downstream"
        offset = float(distance) * FT if supported else 0.0
        variants = {}
        for label, (angle, shift, central) in scenarios.items():
            x, z = profile(aff, image, anchor, 0 if central else offset, angle)
            ties = int(np.sum(np.round(z, 2) == 3.89))
            if shift is not None:
                z[np.abs(x - shift) < width / 2] = floor
            trial = invert(z, r["area"])
            variants[label] = dict(
                **trial, ties=ties, error=trial["width"] - r["width"]
            )
        records[key] = {
            "measured": r["width"],
            "area": r["area"],
            "location": supported,
            "offset": offset if supported else None,
            "flow": r["flow"],
            "quality": r["rating"],
            "variants": variants,
        }
    v = list(records.values())
    groups = {
        "all": v,
        "identified": [r for r in v if r["location"]],
        "unknown": [r for r in v if not r["location"]],
        "low": [r for r in v if r["flow"] <= biggest["flow"]],
        "gap": [r for r in v if biggest["flow"] < r["flow"] < first],
        "high": [r for r in v if r["flow"] >= first],
    }
    for kind in ("Good", "Fair", "Poor"):
        groups[kind] = [r for r in v if r["quality"] == kind]
    metrics = {}
    for k, group in groups.items():
        if not group:
            continue
        metrics[k] = {}
        for label in scenarios:
            x = [r["variants"][label] for r in group]
            metrics[k][label] = {
                "n": len(x),
                "edges": sum(p["edge"] for p in x),
                "mae": float(np.mean([abs(p["error"]) for p in x])),
            }
        if k in ("all", "identified", "unknown", "low", "gap", "high"):
            print(
                k, [(l, round(v["mae"], 1), v["edges"]) for l, v in metrics[k].items()]
            )
    write(
        out / "road.json",
        {
            "records": records,
            "metrics": metrics,
            "anchor": point,
            "width": width,
            "floor": floor,
            "sources": [expected, digest(manifest), digest(station)],
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
