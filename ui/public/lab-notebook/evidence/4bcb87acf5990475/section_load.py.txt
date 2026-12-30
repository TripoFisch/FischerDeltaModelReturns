"""Transect projections on surveyed water, with no additional water storage."""

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import propagate
import section

BASE = Path(__file__).resolve().parent.parent
ZLO = 19 * 0.3048
ZHI = 71 * 0.3048
C = np.sqrt(9.81) / 50.0
MODES = (
    "tr_linear",
    "tr_rouse",
    "tr_wall",
    *[f"tr_{k}_{i}" for k in ("surface", "bed") for i in range(3)],
)


def support(inputs, web):
    report, z, mapped, x, y, stage, ends, _, _ = section.survey(inputs, web)
    reference = json.loads((BASE / "ssc216_fork_20261230/depth.json").read_bytes())
    if report["files"]["11455780.csv"] != reference["file_sha256"]:
        raise ValueError("Unrecognized depth source")
    d = reference["groups"]["all"]
    totals = np.array([d[f"if_surface_total_m_{k}"] for k in ("upper", "lower")])
    depths = [totals.min(), totals[:, 2].mean(), totals.max()]
    axis = ends["to_441_head"] - stage
    length = np.linalg.norm(axis)
    projected = (ends["sensor"] - stage) @ axis / length
    strip, u, cross = section.reach(stage, ends["to_441_head"], x, y, 2500.0)
    measurements = []
    for h, level in zip(depths, (0.0, 0.5, 1.0), strict=True):
        wet = strip & mapped & (abs(z) < 200) & (z < level)
        inside, reaches = section.linked(wet, u, cross, length)
        cells = level - z[inside & (abs(u - projected) <= 50)]
        if not reaches or h <= ZHI or cells.max() < h:
            raise ValueError("Impossible proposed section")
        measurements.append((h, cells))
    return measurements


def coordinate(height, reference, lateral, law):
    if law == "surface":
        return reference - (1 - height) * lateral
    if law == "bed":
        return height * lateral
    if law == "uniform":
        return height * reference + lateral * 0.0
    raise ValueError(law)


def weights(reference, lateral, law, profile, velocity, n):
    """Split at every vertical kink. Distribute probability to neighboring bins."""
    if min(lateral) <= 0 or reference <= ZHI or n < 2:
        raise ValueError("Invalid profile support")
    z0 = coordinate(0.0, reference, lateral, law)
    z1 = coordinate(1.0, reference, lateral, law)
    lower = ((ZLO - z0) / (z1 - z0)).clip(0.0, 1.0)
    upper = ((ZHI - z0) / (z1 - z0)).clip(0.0, 1.0)
    floor = np.exp(-1 - 0.4 / C) if velocity == "log" else 0.0
    bounds = np.vstack(
        (
            np.full_like(lateral, floor),
            np.maximum(floor, lower),
            np.maximum(floor, upper),
            np.ones_like(lateral),
        )
    )
    weights = np.zeros(8 * n + 1)
    quad, prob = np.polynomial.legendre.leggauss(n)
    for a, b in itertools.pairwise(bounds):
        half = (b - a)[:, None] / 2
        t = a[:, None] + half * (quad + 1)
        if velocity == "log":
            vel = np.maximum(0.0, 1 + C / 0.4 * (1 + np.log(t)))
        elif velocity == "wall":
            B = 0.4 / (6 * C)
            vel = (B - 1 / 3 + t - 0.5 * t * t) / B
        else:
            raise ValueError(velocity)
        width = half * prob * lateral[:, None] ** (5 / 3) * vel
        z = coordinate(t, reference, lateral[:, None], law).clip(ZLO, ZHI)
        if profile == "rouse":

            def height(r):
                return np.log((reference - r) / r)

            f = (height(z) - height(ZHI)) / (height(ZLO) - height(ZHI))
        elif profile == "linear":
            f = (ZHI - z) / (ZHI - ZLO)
        else:
            raise ValueError(profile)
        q = (f * 8 * n).clip(0.0, 8 * n)
        j = np.minimum(q.astype(int), 8 * n - 1)
        delta = q - j
        for column, value in ((j, width * (1 - delta)), (j + 1, width * delta)):
            weights += np.bincount(
                column.ravel(), value.ravel(), minlength=len(weights)
            )
    if weights.min() < 0 or not np.isfinite(weights.sum()) or weights.sum() <= 0:
        raise ValueError("Invalid quadrature")
    return weights / weights.sum()


def project(c, w, linear):
    if c.shape[1] != 2 or not np.isfinite(c).all() or np.min(c) <= 0:
        raise ValueError("Nonpositive or missing concentration")
    fraction = np.linspace(0, 1, len(w))
    a, b = c.T
    if linear:
        return a + (b - a) * (fraction @ w)
    return a * (np.exp(np.log(b / a)[:, None] * fraction) @ w)


def rules(sections, n):
    basis = sections[1]
    modes = {
        "tr_linear": weights(*basis, "uniform", "linear", "log", n),
        "tr_rouse": weights(*basis, "uniform", "rouse", "log", n),
        "tr_wall": weights(*basis, "uniform", "rouse", "wall", n),
    }
    for law in ("surface", "bed"):
        for i, (ref, cells) in enumerate(sections):
            modes[f"tr_{law}_{i}"] = weights(ref, cells, law, "rouse", "log", n)
    return modes


def build(inputs, web, out):
    wet = support(inputs, web)
    grid = {
        "geometries": [
            {
                "height_m": h,
                "area_m2": cells.sum(),
                "mapped_cells": len(cells),
                "wet_range_m": [cells.min(), cells.max()],
            }
            for h, cells in wet
        ]
    }
    for n in (32, 64):
        grid[str(n)] = {k: v.tolist() for k, v in rules(wet, n).items()}
    (out / "basis.json").write_text(json.dumps(grid, allow_nan=False) + "\n")


def run(water, archive, out, d):
    grid = json.loads((out / "basis.json").read_bytes())
    rows = {}

    def alternative(base, c, q):
        out = {}
        for key in MODES:
            estimates = []
            for n in (32, 64):
                w = np.array(grid[str(n)][key])
                y = project(c, w, key == "tr_linear")
                if (
                    not np.isfinite(y).all()
                    or np.any(y > np.max(c, axis=1) + 1.0e-10)
                    or np.any(y < np.min(c, axis=1) - 1.0e-10)
                ):
                    raise ValueError("Projection outside concentration range")
                estimates.append(y)
            delta = abs(estimates[0] - estimates[1]).max()
            if delta > 0.01:
                raise ValueError("Insufficient resolution")
            active = q > 0
            out[key] = estimates[1]
            rows[key] = {
                "quadrature_error": delta,
                "inverted_flood_steps": int(((c[:, 1] < c[:, 0]) & active).sum()),
                "flood_steps": int(active.sum()),
                "forecast_levels": len(c),
            }
        return out

    propagate.run(water, archive, out, d, alternative)
    (out / f"{d}-bounds.json").write_text(
        json.dumps(rows, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    if len(sys.argv) == 4:
        build(*map(Path, sys.argv[1:]))
    else:
        run(*map(Path, sys.argv[1:4]), sys.argv[4])
