"""Measure storage-table error against the sampled geometry, not field truth."""

import hashlib
import json
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2.network import ACRE, FT, MIN_BASIN_AREA
from fdmr_plugins.flooded import surveyed_areas

ROOT = Path(__file__).resolve().parents[3]


def datasets():
    for source in ("ground", "bathymetry"):
        for p in sorted((ROOT / "regions").glob("*/" + source + "/*.json")):
            data = json.loads(p.read_bytes())
            if source == "ground":
                bed = np.array([h for h in data["bed"] if h is not None])
                dx = data["dx"]
            else:
                bed = np.array([b[2] for b in data["bins"]])
                dx = data["bin_m"]
            assert len(bed) > 1 and np.isfinite(bed).all()
            yield p, np.sort(bed), dx


def exact(bed, cell, h):
    n = np.searchsorted(bed, h, side="right")
    prefix = np.r_[0, bed.cumsum()]
    return n * cell, cell * (n * h - prefix[n])


def curve(z, a, h):
    prefix = np.r_[0, np.cumsum(np.diff(z) * (a[1:] + a[:-1]) / 2)]
    upper = np.searchsorted(z, h, side="right")
    lower = np.maximum(0, upper - 1)
    area = np.interp(h, z, a)
    volume = np.maximum(0.0, prefix[lower] + (h - z[lower]) * (area + a[lower]) / 2)
    return area, volume


def methods(bed, dx):
    z, a = np.array(surveyed_areas([(0, 0, h, 1) for h in bed], dx)).T
    yield "current", z, a
    count_left = np.searchsorted(bed, z, side="left")
    count_right = np.searchsorted(bed, z, side="right")
    middle = (count_left + count_right) * 0.5 * dx**2
    middle[0] = 0.0
    middle[-1] = a[-1]
    yield "center", z, middle
    # Secants in volume are mean area. Put them at interval midpoints
    # and preserve the lower and upper reported levels.
    grid = np.unique(np.quantile(bed, np.linspace(0, 1, len(z) - 1)))
    _, v = exact(bed, dx**2, grid)
    slopes = np.diff(v) / np.diff(grid)
    x = np.r_[grid[0], (grid[1:] + grid[:-1]) * 0.5, grid[-1]]
    y = np.r_[0, np.maximum.accumulate(np.clip(slopes, 0, a[-1])), a[-1]]
    yield "secants", x, y


def serialized(z, a):
    return (
        np.array([float(f"{v / FT:.3f}") * FT for v in z]),
        np.array([max(MIN_BASIN_AREA, float(f"{v / ACRE:.3f}") * ACRE) for v in a]),
    )


def performance(bed, cell, z, a):
    assert len(z) == len(a) and len(z) <= 49
    if np.any(np.diff(z) <= 1e-6) or np.any(np.diff(a) < 0) or a[0] < 0:
        return {"invalid": True, "rows": len(z)}
    # Uniform level sweep and a separate exact shallow and breakpoint check.
    dense = np.linspace(bed[0], bed[-1], 1001)
    knots = np.unique(np.r_[dense, bed, np.nextafter(bed, -np.inf), z])
    truth_area, truth_volume = exact(bed, cell, knots)
    actual_area, actual_volume = curve(z, a, knots)
    _, truth = exact(bed, cell, dense)
    _, estimate = curve(z, a, dense)
    full_volume = truth[-1]
    full_area = len(bed) * cell
    swings = {}
    for step in [0.05, 0.25, 0.5, 1.0]:
        high = dense + step
        _, raw = exact(bed, cell, high)
        _, reported = curve(z, a, high)
        err = np.abs((raw - truth) - (reported - estimate))
        swings[str(step)] = [
            float(np.mean(err)),
            float(np.max(err)),
            float(np.mean(err) / (step * full_area)),
        ]
    return {
        "rows": len(z),
        "min_gap": np.diff(z).min(),
        "mae_m3": np.mean(abs(truth - estimate)),
        "max_m3": float(abs(truth_volume - actual_volume).max()),
        "typical": np.mean(abs(truth - estimate)) / full_volume,
        "worst": float(abs(truth_volume - actual_volume).max() / full_volume),
        "surface_max": float(abs(truth_area - actual_area).max() / full_area),
        "surface_max_m2": float(abs(truth_area - actual_area).max()),
        "shallow_mae_m3": np.abs(estimate[:101] - truth[:101]).mean(),
        "exchanged": float(np.mean([v[2] for v in swings.values()])),
        "swing_m3_and_fraction": swings,
    }


def run():
    sites = {}
    for p, bed, dx in datasets():
        r = {
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "cells": len(bed),
            "cell_m2": dx**2,
            "type": p.parent.name,
            "raw": {},
            "serialized": {},
        }
        for k, z, a in methods(bed, dx):
            r["raw"][k] = performance(bed, dx**2, z, a)
            r["serialized"][k] = performance(bed, dx**2, *serialized(z, a))
        sites[p.stem] = r
    out = {}
    for label, names in [
        ("all", list(sites)),
        ("other", [k for k in sites if k != "mccormack_williamson"]),
        ("ground", [k for k, v in sites.items() if v["type"] == "ground"]),
        ("bathymetry", [k for k, v in sites.items() if v["type"] == "bathymetry"]),
    ]:
        out[label] = {}
        for mode in ("raw", "serialized"):
            out[label][mode] = {}
            for method in ("current", "center", "secants"):
                rows = [sites[name][mode][method] for name in names]
                out[label][mode][method] = {
                    k: float(f([row[k] for row in rows]))
                    for k, f in [
                        ("typical", np.median),
                        ("worst", np.max),
                        ("surface_max", np.max),
                        ("exchanged", np.median),
                    ]
                }
    return {"summary": out, "sites": sites}


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
