"""Recover hydraulic storage area from the same pool tables used to obtain water."""

import hashlib
import itertools
import json
import os
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2 import network, output, qual_driver, study
from origin import KEYS, cross

HERE = Path(__file__).resolve().parent


def tables():
    # All seven hindcasts used this fixed geometry. Read table columns only.
    f = output.tidefile(Path(os.environ["PKG"]) / "20261119T1200Z-asof")
    grid = qual_driver.grid(f)
    raw = dict(zip(grid.pool_names, grid.vol_tables, strict=True))
    original = json.dumps(
        raw, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()
    return raw, hashlib.sha256(original).hexdigest()


def curve(rows):
    z = []
    a = []
    for height, area in rows:
        if z and height * network.FT <= z[-1] + 1.0e-6:
            continue
        z.append(float(height * network.FT))
        a.append(float(max(area * network.ACRE, network.MIN_BASIN_AREA)))
    z = np.array(z)
    a = np.array(a)
    vol = np.r_[0.0, np.cumsum(np.diff(z) * 0.5 * (a[1:] + a[:-1]))]
    assert len(z) > 1 and np.all(np.diff(z) > 0) and np.all(np.diff(vol) > 0)
    return z, a, vol


def invert(volume, grid):
    """A(V)^2 = A0^2 + 2 dA/dz (V − V0) for each linear area segment."""
    z, a, edge = grid
    k = np.clip(np.searchsorted(edge, volume, side="right") - 1, 0, len(z) - 2)
    delta = volume - edge[k]
    ok = (volume > 0.0) & (volume <= edge[-1])
    slope = (a[k + 1] - a[k]) / (z[k + 1] - z[k])
    area = np.sqrt(np.maximum(0.0, a[k] ** 2 + 2.0 * delta * slope))
    levels = z[k] + 2.0 * delta / (area + a[k])
    interp = np.interp(levels[ok], z, a)
    rebuilt = edge[k[ok]] + 0.5 * (levels[ok] - z[k[ok]]) * (interp + a[k[ok]])
    np.testing.assert_allclose(area[ok], interp, rtol=1.0e-8, atol=1.0e-7)
    np.testing.assert_allclose(volume[ok], rebuilt, rtol=1.0e-8, atol=1.0e-7)
    return np.where(ok, area, 0.0)


def surface(g, w):
    raw, digest = tables()
    assert tuple(raw) == tuple(g.pool_names)
    wet = np.column_stack(
        [
            invert(w.pool_volume[:, p].astype(float), curve(rows))
            for p, rows in enumerate(raw.values())
        ]
    )
    return wet, digest


def independent(grid):
    z, a, edge = grid
    rows = list(zip(z, a, strict=True))
    v = np.array([study.table_volume(rows, l) for l in z])
    np.testing.assert_allclose(edge, v, rtol=1e-12, atol=1e-7)
    # Finite differences at midpoints avoid ambiguous derivative at a table knot.
    ratios = []
    for l, r in itertools.pairwise(z):
        q = 0.5 * (l + r)
        eps = 0.01 * (r - l)
        probe = (
            study.table_volume(rows, q + eps) - study.table_volume(rows, q - eps)
        ) / (2.0 * eps)
        ratios.append(abs(probe / np.interp(q, z, a) - 1.0))
    assert max(ratios) < 1.0e-6
    return {
        "rows": len(z),
        "edge_volume_m3": edge[-1],
        "area_range_m2": [min(a), max(a)],
        "max_relative": max(ratios),
    }


def one(day):
    case, packet, _, _ = cross.prepare(
        day, Path(os.environ["W"]), Path(os.environ["X"])
    )
    _, water, _, _, g, w, sections, clock = case
    take = clock > packet["issue"]
    assert g.dt == 300 and np.all(np.diff(clock) == g.dt)
    area, digest = surface(g, w)
    rows = {}
    for j, name in enumerate(g.pool_names):
        vol = w.pool_volume[take, j].astype(float)
        live = area[take, j]
        mask = g.net.open_pool == j
        q = w.opening_flow[take][:, mask].astype(float)
        release = -np.minimum(q, 0.0).sum() * g.dt
        intake = np.maximum(q, 0.0).sum() * g.dt
        rows[name] = {
            "wet_m2": float(live.mean()),
            "hold_m3": float(vol.mean()),
            "release_m3": float(release),
            "intake_m3": float(intake),
            "openings": int(mask.sum()),
            "dry": int((vol <= 0.0).sum()),
            "unsupported": int(np.sum((vol > 0.0) & (live == 0.0))),
            "turnover_h": float(vol.sum() * g.dt / (release * 3600.0))
            if release > 0.0
            else None,
        }
    mean = float(area[take].sum(axis=1).mean())
    channel = float(sections.surface[take].sum(axis=1, dtype=float).mean())
    return {
        "water": water,
        "issue": int(packet["issue"]),
        "table": digest,
        "steps": int(take.sum()),
        "discrete_cells": [int(v.cells) for v in g.net.basins],
        "channel_m2": channel,
        "open_m2": mean,
        "share": mean / (channel + mean),
        "release_m3": sum(v["release_m3"] for v in rows.values()),
        "pools": rows,
    }


if __name__ == "__main__":
    raw, digest = tables()
    summary = {
        "digest": digest,
        "curves": {k: independent(curve(rows)) for k, rows in raw.items()},
        "issues": {d: one(d) for d in KEYS},
    }
    for day, r in summary["issues"].items():
        print(
            day,
            round(r["share"], 4),
            round(r["open_m2"] / 1e6, 2),
            round(r["release_m3"] / 1e6),
            sum(x["dry"] for x in r["pools"].values()),
            sum(x["unsupported"] for x in r["pools"].values()),
        )
    for name in raw:
        info = [r["pools"][name] for r in summary["issues"].values()]
        print(
            name,
            *[
                (
                    round(min(a[k] or 0.0 for a in info), 2),
                    round(max(a[k] or 0.0 for a in info), 2),
                )
                for k in ("wet_m2", "turnover_h", "dry", "unsupported")
            ],
        )
    (Path(os.environ["U"]) / "ponds.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n"
    )
