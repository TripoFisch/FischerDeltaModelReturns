"""Stage is prescribed. Compare modelled inundation with open-water indications."""

import hashlib
import json
from datetime import datetime

import numpy as np
import shapely as sh
from order import geometry, satellite
from season import BASE, BAY, DATES


def allocate(bed, sill, volume, area):
    # Level for a fixed volume. At a sill a whole depression can enter at once.
    # Share its newly accessible storage on that jump. No fitted free surface.
    assert np.all(sill >= bed - 1.0e-7)
    lo = bed.min() - 1.0
    hi = sill.max() + volume / area + 1.0

    def storage(level):
        return np.where(sill <= level, np.maximum(0.0, level - bed), 0.0) * area

    for _ in range(90):
        level = (lo + hi) * 0.5
        if storage(level).sum() < volume:
            lo = level
        else:
            hi = level
    low, high = storage(lo), storage(hi)
    share = float(
        np.clip((volume - low.sum()) / max(1.0e-16, high.sum() - low.sum()), 0.0, 1.0)
    )
    v = low + share * (high - low)
    assert abs(volume - v.sum()) < 1.0e-5
    return v, hi, float((high - low).sum())


def run():
    work = BASE / "stage"

    def read(name):
        return json.loads((work / name).read_bytes())

    hourly = read("hourly.json")
    direct = read("volumes.json")
    xy, ij, bed, spill, _, meta, origin, scale = geometry()
    area = meta["dx"] ** 2
    owner, z, coord = satellite(xy, ij, origin, scale, meta["dx"])
    fixed = sh.covers(sh.from_wkb((BASE / (BAY + ".wkb")).read_bytes()), sh.points(xy))
    sample = DATES["2025-02"]["time"]
    when = datetime.fromisoformat(sample).timestamp()
    h = np.array(hourly["rows"])
    assert h[0, 0] < when < h[-1, 0]
    flatcells = list(direct["cells"])
    indices = [flatcells.index(int(x + direct["nx"] * y)) for x, y in ij]
    assert sorted(indices) == list(range(len(bed)))
    t, q, values = zip(*direct["rows"], strict=True)
    values = np.asarray(values)[:, indices]
    balance = values.sum(axis=1) - np.array(q) - direct["initial"]
    hdiff = [
        abs(np.interp(st, h[:, 0], h[:, 2]) - sum(row))
        for st, row in zip(t, values, strict=True)
        if st % 3600 == 0
    ]
    assert max(hdiff) < 0.01

    def direct_volume(s):
        assert min(t) <= s <= max(t)
        return np.array([np.interp(s, t, col) for col in values.T])

    def stage(s):
        return np.interp(s, h[:, 0], h[:, 1])

    n = np.bincount(owner)

    def label(j):
        codes = z[:, 0, j]
        clear = np.bincount(owner, weights=np.isin(codes, [4, 5, 6]))
        wet = np.bincount(owner, weights=codes == 6)
        return 2 * clear > n, 2 * wet > clear, wet / np.maximum(clear, 1)

    ok, wet, frac = label(4)

    def scores(pred, j=4):
        use, target, f = label(j)
        return {
            "support": int(sum(use)),
            "wet": int(sum(use & pred)),
            "false_wet": int(sum(pred & ~target & use)),
            "false_dry": int(sum(~pred & target & use)),
            "misses": int(sum((pred != target) & use)),
            "cell_fraction_l1": float(abs(pred[use] - f[use]).sum()),
        }

    def state(s):
        v = direct_volume(s)
        flat, level, _ = allocate(bed, bed, v.sum(), area)
        connected, c_level, jump = allocate(bed, spill, v.sum(), area)
        external = stage(s)
        return {
            "volume": float(v.sum()),
            "external_m": external,
            "flat_m": level,
            "spill_m": c_level,
            "jump_m3": jump,
            "area_km2": float((v > 0).sum() * area / 1e6),
            "depth_m_quantiles": np.quantile(v / area, [0, 0.1, 0.5, 0.9, 1]).tolist(),
            "cells": {
                "native": v > 0,
                "native_1mm": v > area * 0.001,
                "native_1cm": v > area * 0.01,
                "flat": flat > 0,
                "connected": connected > 0,
                "instantaneous": bed < external,
                "fixed": fixed,
            },
        }

    states = {}
    for dt in [-3600, 0, 3600]:
        st = state(when + dt)
        cells = st.pop("cells")
        st["counts"] = {a: scores(b) for a, b in cells.items()}
        if not dt:
            st["shifted_misses"] = {
                a: [scores(b, j)["misses"] for j in range(9)] for a, b in cells.items()
            }
            st["level_sensitivity"] = {
                k: {str(dd): scores(bed < st[k] + dd) for dd in [-0.1, 0.1]}
                for k in ["flat_m", "external_m"]
            }
            v = direct_volume(when)
            st["volume_optical_dry_m3"] = v[ok & ~wet].sum()
            st["volume_optical_wet_m3"] = v[ok & wet].sum()
            st["capacity_wet_at_flat_m3"] = (
                np.maximum(0.0, st["flat_m"] - bed[wet & ok]).sum() * area
            )
            st["capacity_wet_at_external_m3"] = (
                np.maximum(0.0, st["external_m"] - bed[wet & ok]).sum() * area
            )
            st["required_level_confined_m"] = allocate(
                bed[wet & ok], bed[wet & ok], v.sum(), area
            )[1]
        states[str(dt)] = st
    return {
        "metadata": hourly["metadata"],
        "inputs": meta["inputs"],
        "time": sample,
        "sha256": {
            n: hashlib.sha256((work / n).read_bytes()).hexdigest()
            for n in ["hourly.json", "volumes.json"]
        },
        "hours": len(h),
        "comparison_bracket": [r.tolist() for r in h if abs(r[0] - when) < 3600],
        "max_budget_m3": abs(balance).max(),
        "max_hourly_difference_m3": max(hdiff),
        "optical": {
            "pixel_centres": len(coord),
            "support": int(ok.sum()),
            "wet": int(wet[ok].sum()),
            "wet_fraction_area_km2": frac[ok].sum() * area / 1e6,
            "wet_majority_area_km2": wet[ok].sum() * area / 1e6,
        },
        "offset_s": states,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
