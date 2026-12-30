"""Uncropped east-west sections and orientation controls, without datum transfer."""

import math
import sys
from pathlib import Path

import numpy as np
import rasterio
from checksources import BOUND, DR, LIFT, SEC, load, save
from evidence import anchor, field
from fetch import digest
from pyproj import Transformer
from rasterio.transform import Affine
from scipy.ndimage import map_coordinates

STEP = 10.0


def sample(raw, aff, crs, center, offset, extent, theta):
    dx = np.arange(-extent, extent, STEP) + STEP / 2
    ang = math.radians(theta)
    xx = center[0] + dx * math.cos(ang)
    yy = center[1] - offset + dx * math.sin(ang)
    tr = Transformer.from_crs(32610, crs, always_xy=True)
    c, r = ~aff * tr.transform(xx, yy)
    values = map_coordinates(raw, [r - 0.5, c - 0.5], order=1, cval=np.nan)
    assert np.isfinite(values).all() and values.min() > -30
    return dx, values.astype(float)


def width(x, z, area):
    # A horizontal surface, no imposed lateral connection and no assumed bathymetry.
    b = np.sort(z)
    y = (area / STEP + np.cumsum(b)) / np.arange(1, len(b) + 1)
    level = y[y > b][-1]
    wet = z < level
    d = np.maximum(level - z, 0.0)
    assert abs(sum(d) * STEP - area) < 1.0e-6
    near = np.flatnonzero(wet)
    west, east = int(near[0]), int(near[-1])
    return {
        "width": float(STEP * len(near)),
        "level": float(level),
        "edge": bool(west == 0 or east == len(x) - 1),
        "left": float(x[west]),
        "right": float(x[east]),
        "runs": int(1 + sum(np.diff(near) > 1)),
    }


def describe(x, z):
    result = {"flat_m": int(np.sum(np.round(z, 2) == 3.89) * STEP)}
    for key, mask in [("west", x < 0), ("east", x > 0)]:
        index = int(np.argmax(z[mask]))
        result[key] = {
            "max_elevation": float(z[mask][index]),
            "at": float(x[mask][index]),
            "edge": float(z[mask][0 if key == "west" else -1]),
        }
    return result


def run(source, target, boundary, cache, out):
    pairs = field(cache)
    old = load(BOUND, "sections.json")["records"]
    base = load(SEC, "road.json")
    assert (
        digest(source / "elevation.tif")
        == load(LIFT, "sources.json")["2011"]["sha256"]["elevation.tif"]
    )
    with rasterio.open(source / "elevation.tif") as im:
        raw, aff, crs = im.read(1), im.transform, im.crs
    assert digest(target / "bare.npz") == load(DR, "survey.json")["sha256"]["bare.npz"]
    with np.load(target / "bare.npz") as a:
        fine, fa, fc = a["z"], Affine(*a["affine"][:6]), int(a["epsg"])
    center = anchor()[1]
    modes = {
        "wide": (None, 3500, 0.0),
        "narrow": (None, 1400, 0.0),
        "gauge": (0.0, 3500, 0.0),
        "contact": (175.0, 3500, 0.0),
        "north": (-175.0, 3500, 0.0),
        "cw": (None, 3500, -15.0),
        "ccw": (None, 3500, 15.0),
    }
    paths = {}
    targets = {}
    for key, v in {**old, **pairs}.items():
        if key in pairs:
            if not v["aligned"]:
                continue
            offset = float(v["parts"][0]["position"][0]) * 0.3048
            allowed = [
                r for r in pairs.values() if r["aligned"] and r["fold"] != v["fold"]
            ]
        else:
            offset = float(v["distance"]) * 0.3048 if v["distance"] else None
            allowed = [r for r in pairs.values() if r["aligned"]]
        constant = float(np.median([r["width"] for r in allowed]))
        variants = {}
        for name, (val, span, ang) in modes.items():
            dy = (offset or 0.0) if val is None else val
            index = f"{dy:.3f}_{span}_{ang}"
            if index not in paths:
                x, z = sample(raw, aff, crs, center, dy, span, ang)
                a, b = sample(fine, fa, fc, center, dy, 1400, ang)
                nz = z[abs(x) < 1400]
                assert np.allclose(a, x[abs(x) < 1400])
                description = describe(x, z)
                description.update(
                    fine_bias=float(np.mean(nz - b)),
                    fine_mae=float(np.mean(abs(nz - b))),
                )
                paths[index] = x, z, description
            x, z, _ = paths[index]
            for cut in (False, True):
                terrain = (
                    np.where(abs(x) < base["width"] / 2, base["floor"], z) if cut else z
                )
                trial = width(x, terrain, v["area"])
                trial.update(profile=index, error=trial["width"] - v["width"])
                variants[name + ("_cut" if cut else "")] = trial
        targets[key] = {
            "sample": "earlier" if key in old else "paired",
            "width": v["width"],
            "area": v["area"],
            "offset": offset,
            "quality": v["rating"],
            "constant_error": constant - v["width"],
            "scenarios": variants,
        }
    stats = {}
    for group in ("earlier", "paired", "low", "gap", "high", "bounded"):
        records = [
            v
            for k, v in targets.items()
            if group == v["sample"]
            or (group == "bounded" and v["offset"] is not None)
            or (
                k in old
                and group
                == (
                    "low"
                    if old[k]["flow"] <= 275.522918
                    else "high"
                    if old[k]["flow"] >= 509.703238
                    else "gap"
                )
            )
        ]
        errors = {}
        for name in variants:
            y = [r["scenarios"][name] for r in records]
            errors[name] = {
                "mae": float(np.mean([abs(b["error"]) for b in y])),
                "edges": sum(b["edge"] for b in y),
                "multi": sum(b["runs"] > 1 for b in y),
            }
        stats[group] = {
            "n": len(records),
            "mae_constant": float(np.mean([abs(r["constant_error"]) for r in records])),
            "errors": errors,
        }
        print(
            group,
            len(records),
            round(stats[group]["mae_constant"]),
            [
                (name, round(k["mae"]), k["edges"])
                for name, k in errors.items()
                if name
                in (
                    "wide",
                    "wide_cut",
                    "narrow_cut",
                    "gauge_cut",
                    "contact_cut",
                    "north_cut",
                    "cw_cut",
                    "ccw_cut",
                )
            ],
        )
    for key, v in paths.items():
        if key.endswith("_3500_0.0"):
            print(key, v[2])
    save(
        out / "profiles.json",
        {
            "step": STEP,
            "profiles": {k: v[2] for k, v in paths.items()},
            "observations": targets,
            "statistics": stats,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
