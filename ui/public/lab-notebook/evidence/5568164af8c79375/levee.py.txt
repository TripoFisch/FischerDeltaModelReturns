"""Width limited by actual shoulders, with explicit storage discontinuities."""

import json
import sys
from pathlib import Path

import numpy as np
import rasterio
from checksources import LIFT, SEC, load, save
from evidence import anchor
from fetch import digest
from wide import STEP, sample, width


def contiguous(z, x, area, center):
    j = int(np.argmin(abs(x - center)))
    limits = np.r_[
        np.maximum.accumulate(z[:j][::-1])[::-1], np.maximum.accumulate(z[j:])
    ]
    limits[:j] = np.maximum(limits[:j], z[j])
    # Invert area separately between consecutive spill levels. When a previously
    # disconnected pool opens, do not interpolate across a finite storage jump.
    loc = np.argsort(limits)
    h = limits[loc]
    v = (area / STEP + np.cumsum(z[loc])) / np.arange(1, len(z) + 1)
    candidates = np.flatnonzero((v >= h) & (v < np.r_[h[1:], np.inf]))
    if not len(candidates):
        return None
    assert len(candidates) == 1
    y = v[candidates[0]]
    depth = np.where(limits <= y, np.maximum(y - z, 0), 0)
    assert abs(STEP * sum(depth) - area) < 1.0e-6
    return {"width": float(STEP * np.sum(depth > 0)), "level": float(y)}


def manufactured():
    x = np.arange(-2, 3) * STEP
    flat = np.array([9.0, 0.0, 0.0, 0.0, 9.0])
    assert contiguous(flat, x, 60, 0) == {"width": 30.0, "level": 2.0}
    pool = np.array([9.0, 0.0, 2.0, 0.0, 9.0])
    assert contiguous(pool, x, 30, -10) is None
    assert contiguous(pool, x, 70, -10) == {"width": 30.0, "level": 3.0}


def run(source, target, boundary, cache, out):
    manufactured()
    point = anchor()[1]
    prior = json.loads((out / "profiles.json").read_bytes())["observations"]
    cut = load(SEC, "road.json")
    assert (
        digest(source / "elevation.tif")
        == load(LIFT, "sources.json")["2011"]["sha256"]["elevation.tif"]
    )
    with rasterio.open(source / "elevation.tif") as im:
        raw, aff, crs = im.read(1), im.transform, im.crs
    data = {}
    for i, v in prior.items():
        cases = {}
        for k, angle in (("wide", 0.0), ("cw", -15.0), ("ccw", 15.0)):
            dx, z = sample(raw, aff, crs, point, v["offset"] or 0.0, 3500, angle)
            lo = int(np.argmax(np.where(dx < 0, z, -np.inf)))
            hi = int(np.argmax(np.where(dx > 0, z, -np.inf)))
            assert dx[lo] < -150 and dx[hi] > 0
            inner = z[lo : hi + 1]
            x = dx[lo : hi + 1]
            top = float(min(inner[0], inner[-1]))
            variants = {}
            for name, center in [
                ("raw", None),
                ("cut", 0.0),
                ("west50", -50.0),
                ("west150", -150.0),
            ]:
                h = (
                    inner
                    if center is None
                    else np.where(
                        abs(x - center) < cut["width"] / 2, cut["floor"], inner
                    )
                )
                for label, value in [
                    ("all", width(x, h, v["area"])),
                    ("connected", contiguous(h, x, v["area"], center or 0.0)),
                ]:
                    ref = v["scenarios"][k if center is None else k + "_cut"]
                    if value is None:
                        record = {"status": "gap"}
                    else:
                        record = {
                            "status": "ok" if value["level"] < top else "shoulder",
                            "w": value["width"],
                            "error": value["width"] - v["width"],
                            "unbounded_error": ref["error"],
                            "z": value["level"],
                        }
                    variants[label + "_" + name] = record
            cases[k] = {
                "bounds": [float(x[0]), float(x[-1])],
                "limit": top,
                "trials": variants,
            }
        data[i] = {
            "group": v["sample"],
            "located": v["offset"] is not None,
            "quality": v["quality"],
            "cases": cases,
        }
    scores = {}
    for label, rows in [
        ("earlier", [r for r in data.values() if r["group"] == "earlier"]),
        ("paired", [r for r in data.values() if r["group"] == "paired"]),
        ("located", [r for r in data.values() if r["located"]]),
        ("nonpoor", [r for r in data.values() if r["quality"] != "Poor"]),
    ]:
        scores[label] = {}
        for k in cases:
            result = {}
            for name in variants:
                vals = [r["cases"][k]["trials"][name] for r in rows]
                comparisons = [r for r in vals if r["status"] == "ok"]
                result[name] = {
                    "n": len(rows),
                    "gaps": sum(r["status"] == "gap" for r in vals),
                    "overtopped": sum(r["status"] == "shoulder" for r in vals),
                    "ok": len(comparisons),
                }
                if comparisons:
                    result[name].update(
                        {
                            p: float(np.mean([abs(r[p]) for r in comparisons]))
                            for p in ("error", "unbounded_error")
                        }
                    )
            scores[label][k] = result
        print(
            label,
            [
                (
                    n,
                    v["ok"],
                    v["gaps"],
                    v["overtopped"],
                    round(v.get("error", -1)),
                    round(v.get("unbounded_error", -1)),
                )
                for n, v in scores[label]["wide"].items()
            ],
        )
    save(out / "shoulders.json", {"profiles": data, "results": scores})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
