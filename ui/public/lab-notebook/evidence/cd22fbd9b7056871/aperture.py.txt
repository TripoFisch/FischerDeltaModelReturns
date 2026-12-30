"""Pressure-driven wet cell currents at D, independent of the previous passage ownership."""

import json
import sys
from pathlib import Path

import numpy as np
from circulation import DT
from replay import DATES
from scipy.ndimage import label
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from strip_sections import OLD, PRIOR, ROOT, WINDOW, landscape


def domain(wet, path, cap, band):
    # Terminals are wet connected portions of the two end bands, not whole half planes.
    start, end = path[[0, -1]]
    axis = end - start
    axis = axis / np.linalg.norm(axis)
    pixels = np.argwhere(wet > 0)
    dist = cKDTree(path).query(pixels)[0] * 10.0
    near = np.zeros(wet.shape, bool)
    near[tuple(pixels[dist <= cap].T)] = True
    connected, _ = label(near)
    idx = connected[tuple(start)]
    if not idx or idx != connected[tuple(end)]:
        return None
    region = connected == idx
    along = (
        np.einsum("i,ijk->jk", axis, np.indices(wet.shape) - start[:, None, None])
        * 10.0
    )
    total = 10.0 * np.linalg.norm(end - start)
    terminals = []
    for seed, test in ((start, along <= band), (end, along >= total - band)):
        zones, _ = label(region & test)
        assert zones[tuple(seed)] > 0
        terminals.append(zones == zones[tuple(seed)])
    assert not (terminals[0] & terminals[1]).any()
    return region, *terminals


def graph(wet, mask, n):
    """A 10 m square face exchanges water through two half-cell Manning losses."""
    cell = np.full(wet.shape, -1, int)
    cell[mask] = np.arange(mask.sum())
    pairs = []
    for a, b in ((cell[1:], cell[:-1]), (cell[:, 1:], cell[:, :-1])):
        keep = (a >= 0) & (b >= 0)
        pairs.append(np.column_stack((a[keep], b[keep])))
    edges = np.vstack(pairs)
    hh = wet[mask][edges]
    resistance = np.sum(5.0 * (n / (10.0 * hh ** (5.0 / 3.0))) ** 2, axis=1)
    weights = 1.0 / np.sqrt(resistance)
    inc = csr_matrix(
        (
            np.tile([1.0, -1.0], len(edges)),
            (np.arange(len(edges) * 2) // 2, edges.ravel()),
        ),
        shape=(len(edges), mask.sum()),
    )
    return inc, weights, edges


def potentials(inc, c, fixed, values):
    """Damped Newton continuation of the convex 3/2 energy, checked at zero smoothing."""
    interior = ~fixed
    grad = inc[:, interior]
    x = values.copy()
    x[interior] = spsolve(grad.T @ grad, -grad.T @ (inc @ x))
    iterations = []
    for eps in (1.0e-2, 1.0e-4, 1.0e-6, 1.0e-9, 1.0e-12, 1.0e-15):
        for step in range(50):
            d = inc @ x
            den = d * d + eps * eps
            flux = c * d / den**0.25
            mass = grad.T @ flux
            gap = max(abs(mass))
            if gap < max(1.0e-9, 1e-8 * max(abs(flux))):
                break
            slope = c * (0.5 * d * d + eps * eps) / den**1.25
            delta = spsolve(grad.T @ diags(slope) @ grad, -mass)
            # Find a descent step using the derivative to avoid cancellation in energy.
            line = grad @ delta
            factor = 1.0
            while factor > 2.0**-24:
                trial = d + factor * line
                deriv = (c * trial / (trial**2 + eps**2) ** 0.25) @ line
                if deriv <= -0.8 * (mass @ delta):
                    break
                factor *= 0.5
            x[interior] += factor * delta
        iterations.append(step + 1)
    return x, iterations


def solve(wet, region, hi, lo, n):
    inc, c, edges = graph(wet, region, n)
    sources = hi[region]
    sinks = lo[region]
    boundary = sources | sinks
    x, steps = potentials(inc, c, boundary, sources.astype(float))
    dh = inc @ x
    flow = c * np.sign(dh) * np.sqrt(abs(dh))
    residual = inc.T @ flow
    start = float(residual[sources].sum())
    stop = float(-residual[sinks].sum())
    diss = float(flow @ dh)
    metrics = {
        "cells": len(x),
        "faces": len(c),
        "iterations": steps,
        "conductance": start,
        "exiting": stop,
        "unit_dissipation": diss,
        "mass_relative": float(max(abs(residual[~boundary])) / start),
        "end_relative": abs(start - stop) / start,
        "power_relative": abs(diss - start) / start,
        "lowest": float(x.min()),
        "highest": float(x.max()),
    }
    metrics["valid"] = bool(
        max(metrics[k] for k in ("mass_relative", "end_relative", "power_relative"))
        < 1e-6
        and x.min() >= -1e-9
        and x.max() <= 1 + 1e-9
    )
    heads = np.full(wet.shape, np.nan)
    heads[region] = x
    return metrics, heads, edges, flow


def pressure(root):
    records = {}
    for d in DATES:
        with np.load(root / (d + "-pool.npz")) as f:
            z = f["stage"][:, 2]
            records[d] = (
                float(DT * np.sqrt(abs(z)).sum()),
                float(DT * abs(f["net"][:, 2]).sum()),
            )
    return records


def scale(row, press, limit):
    volume = {}
    for day, (cum, old) in press.items():
        new = cum * row["conductance"]
        volume[day] = {
            "stage_integral": cum,
            "parent_gross_m3": old,
            "rectangular_m3": cum * limit,
            "cell_m3": new,
            "ratio": new / old,
            "passed": 0.8 <= new / old <= 1.2,
        }
    return volume


def evaluate(inputs, folder, out):
    archive = json.loads((PRIOR / "geometry.json").read_bytes())
    reference = json.loads((ROOT / "sections.json").read_bytes())
    path = np.asarray(archive["path_rc"]["DA"])
    n = archive["manning"]
    _, _, z, _, _, _, _, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    z = z[WINDOW].astype(float)
    depth = np.where((z < 0.0) & (z > -200.0), -z, 0.0)
    press = pressure(folder)
    records = {}
    for title, wet in (
        ("mapped", np.where(mapped[WINDOW], depth, 0.0)),
        ("bare", depth),
    ):
        for cap, band in ((40, 20), (100, 20), (200, 20), (100, 10)):
            name = f"{title}-{cap}-{band}"
            model = domain(wet, path, cap, band)
            if model is None:
                records[name] = {"connected": False}
                print(name, "disconnected")
                continue
            row, heads, edges, flow = solve(wet, *model, n)
            row["connected"] = True
            records[name] = row
            if not row["valid"]:
                print(name, "invalid", row)
                continue
            limit = reference[str(cap)]["DA"]["friction"] ** -0.5
            row["rectangular"] = limit
            row["exchange"] = scale(row, press, limit)
            print(
                name,
                "cells",
                row["cells"],
                "conductance",
                round(row["conductance"], 2),
                "1D",
                round(limit, 2),
                "relative",
                row["mass_relative"],
                "ratios",
                np.round([item["ratio"] for item in row["exchange"].values()], 3),
            )
            if name == "mapped-100-20":
                np.savez(
                    folder / "aperture.npz",
                    wet=wet,
                    head=heads,
                    path=path,
                    edges=edges,
                    flow=flow,
                    hi=model[1],
                    lo=model[2],
                )
    (out / "aperture.json").write_text(
        json.dumps(records, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    evaluate(*map(Path, sys.argv[1:4]))
