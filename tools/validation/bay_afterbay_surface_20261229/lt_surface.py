"""Scene contrasts at the native proxy and nested geographic and quality stresses."""

import numpy as np
from scipy.ndimage import distance_transform_edt

from lt_catalog import YEARS, check, read, save
from lt_mask import geography, quality, retrieve

CASES = {
    "main": (4, 2, 0, 0, False),
    "shore_60m": (2, 2, 0, 0, False),
    "shore_180m": (6, 2, 0, 0, False),
    "uncertainty_1K": (4, 1, 0, 0, False),
    "uncertainty_3K": (4, 3, 0, 0, False),
    "west": (4, 2, -100, 0, False),
    "east": (4, 2, 100, 0, False),
    "south": (4, 2, 0, -100, False),
    "north": (4, 2, 0, 100, False),
    "cloud": (4, 2, 0, 0, True),
    "axial": (4, 2, 0, 0, False),
}


def report(w, t, u, blocks):
    b, n = np.unique(blocks[w], return_counts=True)
    a = t[w]
    e = u[w]
    result = {
        "cells": int(a.size),
        "nominal_km2": float(a.size * 0.0009),
        "blocks": len(b),
        "fuller_blocks": int((n >= 9).sum()),
    }
    if a.size < 25 or (n >= 9).sum() < 3:
        return result
    labels = blocks[w]
    medians = [
        np.median(a[labels == i]) for i, count in zip(b, n, strict=True) if count >= 9
    ]
    return result | {
        "median": np.median(a),
        "low": np.median(a - e),
        "high": np.median(a + e),
        "blocks_median": np.median(medians),
        "uncertainty": np.median(e),
        "central_half": np.quantile(a, [0.25, 0.75]),
    }


def contrast(s, n):
    if "median" not in s or "median" not in n:
        return None
    return {
        "median": s["median"] - n["median"],
        "block": s["blocks_median"] - n["blocks_median"],
        "low": s["low"] - n["high"],
        "high": s["high"] - n["low"],
    }


def compare(x, y, labels, shape, arrays, case):
    margin, limit, dx, dy, strict = CASES[case]
    t, u, qa = arrays
    ok = quality(qa, strict)
    water = ok & shape
    # Extend invalid support by a full cell at each cut edge.
    clearance = distance_transform_edt(np.pad(water, 1))[1:-1, 1:-1]
    interior = water & (clearance >= margin)
    keep = interior & np.isfinite(t + u) & (u <= limit)
    r = y if case == "axial" else np.hypot(x - dx, y - dy)
    north = y >= dy
    sectors = {
        "south": (r >= 500) & (r < 2000) & north,
        "middle": (r >= 2000) & (r < 5000) & north,
        "north": (r >= 5000) & north,
        "pooled": north & (r >= 500),
    }
    blocks = (np.floor(x / 300).astype(int) + 100) * 200 + np.floor(y / 300).astype(int)
    out = {k: report(keep & sector, t, u, blocks) for k, sector in sectors.items()}
    out.update(
        water_cells=int(water.sum()),
        interior_cells=int(interior.sum()),
        retained=int(keep.sum()),
        components={
            str(i): int((keep & (labels == i)).sum()) for i in np.unique(labels[shape])
        },
        contrast=contrast(out["south"], out["north"]),
    )
    return out


def decode(k, item):
    p, _ = retrieve(k, item)
    with np.load(p, allow_pickle=False) as z:
        raw = z["lwir11"]
        q = z["qa"]
        flags = z["qa_pixel"]
    assert raw.shape == q.shape == flags.shape and raw.dtype == np.uint16
    assert q.dtype == np.int16
    t = np.where(raw > 0, raw.astype(float) * 0.00341802 + 149 - 273.15, np.nan)
    u = np.where(q >= 0, q.astype(float) * 0.01, np.nan)
    return t, u, flags


def stats(rows):
    valid = {k: r["contrast"] for k, r in rows.items() if r["contrast"] is not None}
    answer = {"images": len(valid), "missing": [k for k in rows if k not in valid]}
    if not valid:
        return answer
    med = np.array([x["median"] for x in valid.values()])
    answer.update(
        positive=int((med > 0).sum()),
        minimum=med.min(),
        maximum=med.max(),
        positive_low=sum(r["low"] > 0 for r in valid.values()),
        negative_high=sum(r["high"] < 0 for r in valid.values()),
        medians={
            k: np.median([z[k] for z in valid.values()])
            for k in ("median", "block", "low", "high")
        },
    )
    if len(valid) > 1:
        answer["without_one"] = {
            k: np.median(np.delete(med, i)) for i, k in enumerate(valid)
        }
    return answer


def main():
    check("chosen")
    x, y, labels, geography_report = geography()
    groups = geography_report["large_components"]
    assert all(
        point["nearest_label"] == groups[0]["label"]
        for point in geography_report["names"].values()
    )
    shape = labels == groups[0]["label"]
    detached = {}
    results = {name: {} for name in CASES}
    for key, scene in read("scenes").items():
        arrays = decode(key, scene)
        detached[key] = {
            str(group["label"]): compare(
                x, y, labels, labels == group["label"], arrays, "main"
            )["pooled"]
            for group in groups[1:4]
        }
        for name in CASES:
            results[name][key] = compare(x, y, labels, shape, arrays, name)
    save("surface", results)
    save("detached", detached)
    tests = {k: stats(v) for k, v in results.items()}
    annual = {
        str(y): stats(
            {k: v for k, v in results["main"].items() if k.startswith(str(y))}
        )
        for y in YEARS
    }
    save("sensitivity", {"across_dates": tests, "annual": annual})
    for key, r in tests.items():
        print(key, r["images"], r.get("positive"), r.get("medians"))


if __name__ == "__main__":
    main()
