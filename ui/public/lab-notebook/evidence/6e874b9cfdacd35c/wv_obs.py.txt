"""Acquisition-specific timing and open-water area in the predetermined corridors."""

import json
from datetime import datetime

import numpy as np
from gl_source import digest, iso, openings

from wv_common import BANDS, SCR, SITE, check, put, read
from wv_shape import RAD, Y, layers, river
from wv_tiles import selected, used

SHIFT = {
    "main": (0, 0),
    "north": (-1, 0),
    "south": (1, 0),
    "east": (0, 1),
    "west": (0, -1),
}


def regions(distance):
    eligible = RAD <= 700
    areas = {}
    for k, (i, j) in SHIFT.items():
        areas[k] = np.roll(eligible & (distance <= 60), (i, j), axis=(0, 1))
    areas["wide"] = eligible & (distance <= 90)
    areas["tight"] = eligible & (distance <= 30)
    areas["stem"] = areas["main"] & (Y >= SITE[1] - 200)
    areas["lobe"] = areas["main"] & (Y < SITE[1] - 200)
    areas["strict"] = areas["main"]
    return areas


def metric(patches, valid, mask):
    denom = mask.sum()
    support = (mask & valid).sum()
    raw = (patches & mask & valid).sum()
    return {
        "raw": raw * 100,
        "support": support,
        "pixels": denom,
        "normal": raw * 100 * denom / support if support >= 0.9 * denom else None,
    }


def raw(item):
    path = SCR / (item["id"] + ".npz")
    note = json.loads(path.with_suffix(".receipt").read_bytes())
    assert note["sha256"] == digest(path)
    with np.load(path, allow_pickle=False) as f:
        data = {k: f[k] for k in BANDS}
        for key, v in data.items():
            from hashlib import sha256

            r = note["bands"][key]
            assert sha256(v.tobytes()).hexdigest() == r["array_sha256"]
            assert r["href"] == item["assets"][key]
    return data, note


def areas():
    stats, distance, _ = river()
    assert read("corridor")["area_m2"] == stats["area_m2"]
    masks = regions(distance)
    summary = {}
    receipts = {}
    for item in selected():
        data, note = raw(item)
        ident = item["id"]
        found, valid, classes = layers(data)
        receipts[ident] = note
        table = {
            zone: {
                name: metric(
                    water, valid if zone != "strict" else valid & (classes != 7), mask
                )
                for name, water in found.items()
            }
            for zone, mask in masks.items()
        }
        summary[ident] = {
            "class_counts": np.bincount(classes.ravel(), minlength=12).tolist(),
            "metrics": table,
        }
    put(
        "pixels",
        {"spatial": summary, "receipts": receipts, "transferred_bytes": used()},
    )


def times(y):
    assert y in (2024, 2026)
    results = {}
    for civil in (False, True):
        t, a, _, ts, x, quality, _ = openings(y, civil)
        for item in selected():
            when = datetime.fromisoformat(item["timestamp"])
            if when.year != y:
                continue
            epoch = when.timestamp()
            idx = np.argmin(abs(ts - epoch))
            assert abs(ts[idx] - epoch) <= 450
            j = np.argmin(abs(t - epoch))
            info = {
                "nearest": iso(ts[idx]),
                "offset_seconds": ts[idx] - epoch,
                "hour": iso(t[j]),
                "clock": "civil" if civil else "fixed",
            }

            def value(z):
                return z if np.isfinite(z) else None

            info["stage"] = value(x["stage"][idx])
            info["flow"] = value(x["flow"][idx])
            info["level_flag"] = bool(quality["stage"][idx])
            info["flow_flag"] = bool(quality["flow"][idx])
            for lag in (1, 3, 6):
                for key in ("total", "branch"):
                    info[f"{key}_{lag}"] = value(a[key][j - lag])
            info["outlets"] = value(a["outlet"][j - 3] + a["low"][j - 6])
            info["near_gap"] = bool(np.any(~np.isfinite(x["stage"][idx - 4 : idx + 5])))
            for key in ("stage", "flow"):
                data = x[key][idx - 4 : idx + 5]
                valid = data[np.isfinite(data)]
                info[key + "_spread1h"] = np.ptp(valid) if valid.size else None
            results.setdefault(item["id"], {})[info["clock"]] = info
    return results


if __name__ == "__main__":
    check()
    areas()
    put("timing", times(2024) | times(2026))
