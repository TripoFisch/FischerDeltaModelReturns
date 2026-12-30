"""Distinguish shape at fixed water count from transfer of past water coverage."""

import hashlib
import json
import sys
from datetime import date

import numpy as np
import shapely as sh
from fdmr_plugins.flooded import KY
from fdmr_plugins.flooded import ground as native
from pyproj import Transformer
from scipy.spatial import cKDTree
from scipy.stats import rankdata
from season import BASE, BAY, DATES, PROJ, classifications
from terrain import KEY, REGION, load

INV = Transformer.from_crs(32610, 4326, always_xy=True).transform


def geometry(*, use_face=False):
    old, ij, bed, spill, dist, meta = load()
    source = REGION / "ground.toml"
    meta["inputs"][source.name] = hashlib.sha256(source.read_bytes()).hexdigest()
    spec = next(a for a in native.config(REGION)["area"] if a["name"] == KEY)
    b = native.read_block(REGION / "ground" / (KEY + ".json"))
    works = native.apply_works(b, spec["works"], date(2025, 2, 1), KEY)
    dx = b.dx
    face_kx = native.metres_per_lon(b.lat0 + b.ny * dx / KY / 2)
    kx = native.raster_longitude_m(REGION, KEY, b)
    assert kx != native.KX
    if use_face:
        kx = face_kx
    origin = np.array([b.lon0, b.lat0])
    scale = np.array([kx, KY])
    xy = origin + (ij + 0.5) * dx / scale
    active = []
    for k, j, p in native.face_points(works):
        node, faces, heights = works.breaches[k]
        if heights[j] >= 4.43:
            continue
        cell, _side = faces[j]
        centre = xy[np.flatnonzero((ij[:, 0] + ij[:, 1] * b.nx) == cell)[0]]
        face_centre = origin + (centre - origin) * scale / np.array([face_kx, KY])
        offset = float(np.linalg.norm((face_centre - p) * np.array([face_kx, KY])))
        assert abs(offset - 0.5 * dx) < 1e-5
        active.append((node, cell, round(heights[j], 2)))
    assert sorted(active) == sorted(
        (f["node"], f["cell"], f["crest"]) for f in meta["openings"]
    )
    meta["native_faces"] = [list(row) for row in active]
    meta["kx"] = kx
    if not use_face:
        meta["face_kx"] = face_kx
    meta["gross_km2"] = dx * dx * len(ij) / 1e6
    meta["constant_kx_displacement_m"] = (
        np.quantile(np.abs(old[:, 0] - xy[:, 0]) * kx, [0, 0.5, 1]).round(3).tolist()
    )
    assert not meta["unreachable"]
    # Minimum spill + steps in terrain.py used the independently identified same cells.
    # The sole rounded 3.87 m instead of 3.867 m is above every minimum-spill route.
    assert spill.max() < 3.8
    return xy, ij, bed, spill, dist, meta, origin, scale


def satellite(xy, ij, origin, scale, dx):
    pts = np.column_stack(PROJ(*xy.T))
    bounds = np.floor(pts.min(axis=0) / 20) * 20 - 100
    upper = np.ceil(pts.max(axis=0) / 20) * 20 + 100
    x, y = np.meshgrid(
        *[np.arange(lo + 10, hi, 20) for lo, hi in zip(bounds, upper, strict=True)]
    )
    px = np.column_stack([x.ravel(), y.ravel()])
    coord = np.column_stack(INV(*px.T))
    ids = np.floor((coord - origin) * scale / dx).astype(int)
    d, owners = cKDTree(ij).query(ids)
    hits = d == 0
    owner = owners[hits]
    values = classifications(px[hits])
    return owner, values, coord[hits]


def fill(order, amount):
    # Share the partial tied level equally, even on a flat floodplain.
    _, ii, sizes = np.unique(order, return_counts=True, return_inverse=True)
    start = sizes.cumsum() - sizes
    return np.clip((amount - start) / sizes, 0, 1)[ii]


def compare(pred, target, fraction, ok):
    p = pred[ok]
    t = target[ok]
    missing = (1.0 - p[t]).sum()
    extra = p[~t].sum()
    return np.round(
        [extra + missing, extra, missing, np.abs(p - fraction[ok]).sum(), p.sum()], 4
    ).tolist()


def score(owner, labels, orders, base):
    total = np.bincount(owner, minlength=len(orders["bed"]))
    assert total.min() > 0

    def bycell(a):
        return np.column_stack(
            [np.bincount(owner, weights=x, minlength=len(orders["bed"])) for x in a.T]
        ).T

    clear = bycell(np.isin(labels, [4, 5, 6]))
    water = bycell(labels == 6)
    valid = 2 * clear > total
    wet = 2 * water > clear
    fractions = water / np.maximum(clear, 1)
    row = {}
    for t, key in enumerate(sorted(DATES)):
        ok = valid[t]
        count = int(wet[t, ok].sum())
        case = {
            "use": int(ok.sum()),
            "wet": count,
            "supported_mixed": int(
                np.sum(ok & (fractions[t] > 0) & (fractions[t] < 1))
            ),
            "ties": int(np.sum(ok & (water[t] * 2 == clear[t]))),
            "wet_fraction_sum": round(float(fractions[t, ok].sum()), 3),
        }

        def test(p, t=t, ok=ok):
            return compare(p, wet[t], fractions[t], ok)

        case["controls"] = {label: test(p) for label, p in base.items()}
        case["equal_count"] = {}
        for name, r in orders.items():
            est = np.zeros(len(r))
            est[ok] = fill(r[ok], count)
            assert abs(est.sum() - count) < 1e-7
            case["equal_count"][name] = test(est)
        if t >= 4:
            counts = (valid[:4] & wet[:4]).sum(axis=1)
            old = t - 4
            desired = counts[old] if valid[old].any() else np.median(counts)
            case["prior_count"] = float(desired)
            case["forward"] = {k: test(fill(r, desired)) for k, r in orders.items()}
            season = np.where(
                valid[old],
                wet[old],
                (wet[:4] & valid[:4]).sum(axis=0) * 2 > valid[:4].sum(axis=0),
            )
            case["forward"]["template"] = test(season.astype(float))
            case["template_fallback"] = int((ok & ~valid[old]).sum())
        row[key] = case
    return row


def evaluate(owner, raw, bed, spill, dist, initial, fixed):
    # Discrete orthogonal steps, then bed as the secondary sort key.
    distance = np.unique(dist, return_inverse=True)[1] * 2 + rankdata(bed) / len(bed)
    orders = {"bed": bed, "spill": spill, "distance": distance}
    base = {"level": (bed <= initial).astype(float), "map": fixed.astype(float)}
    out = []
    for j in range(9):
        out.append(score(owner, raw[:, :, j], orders, base))
    return out


def run():
    xy, ij, bed, spill, dist, meta, origin, scale = geometry(
        use_face="--face" in sys.argv
    )
    owner, z, coords = satellite(xy, ij, origin, scale, meta["dx"])
    meta["pixel_centres"] = len(coords)
    meta["min_max_count"] = [int(fn(np.bincount(owner))) for fn in (np.min, np.max)]
    mask = sh.from_wkb((BASE / (BAY + ".wkb")).read_bytes())
    sh.prepare(mask)
    fixed = sh.covers(mask, sh.points(xy))
    cells = evaluate(owner, z, bed, spill, dist, meta["initial"], fixed)
    row = next(
        r
        for r in json.loads((BASE / "atlas" / "mask.json").read_bytes())[BAY]
        if r["id"] == KEY
    )
    markers = np.asarray(row["points"])
    assert len(markers) == 1500
    idx = np.floor((markers - origin) * scale / meta["dx"]).astype(int)
    d, i = cKDTree(ij).query(idx)
    ok = d == 0
    meta["outside_sample_frame"] = int((~ok).sum())
    meta["above_level_samples"] = int((bed[i[ok]] > meta["initial"]).sum())
    raw = classifications(np.column_stack(PROJ(*markers[ok].T)))
    sample = evaluate(
        np.arange(ok.sum()),
        raw,
        bed[i[ok]],
        spill[i[ok]],
        dist[i[ok]],
        meta["initial"],
        np.array(row["wet"])[ok],
    )
    result = {
        "meta": meta,
        "metrics": [
            "mistakes",
            "false_water",
            "false_dry",
            "fraction_l1",
            "predicted_wet",
        ],
        "cells": cells,
        "markers": sample,
    }
    (
        BASE
        / "season"
        / ("face_midpoint.json" if "--face" in sys.argv else "rank.json")
    ).write_text(json.dumps(result, indent=1) + "\n")
    print(
        {
            k: v
            for k, v in meta.items()
            if k not in ["openings", "inputs", "native_faces"]
        }
    )
    for group in [cells, sample]:
        for key, v in group[4].items():
            print(
                key,
                v["use"],
                v["wet"],
                *[
                    round(r[0], 1)
                    for block in ("controls", "equal_count", "forward")
                    for r in v.get(block, {}).values()
                ],
            )
        for k in ("spill", "distance"):
            print(
                k,
                [
                    sum(
                        v["forward"][k][0] < v["forward"]["bed"][0]
                        for v in t.values()
                        if "forward" in v
                    )
                    for t in group
                ],
            )


if __name__ == "__main__":
    run()
