"""Relative cross-slope shape and effective head, with blind season exclusions."""

import math
import sys
from pathlib import Path

import numpy as np
import rasterio
from bounded import season
from checksources import LIFT, load, save
from evidence import G, anchor, field
from fetch import digest
from kinetic import report, solve
from overflow import discharge, fit, route
from paired import combined
from wide import STEP, sample

FREE = math.sqrt(G) * (2 / 3) ** 1.5


def terrain(source):
    _, point = anchor()
    assert (
        digest(source / "elevation.tif")
        == load(LIFT, "sources.json")["2011"]["sha256"]["elevation.tif"]
    )
    with rasterio.open(source / "elevation.tif") as im:
        raw, aff, crs = im.read(1), im.transform, im.crs

    def west(dy):
        dx, z = sample(raw, aff, crs, point, dy, 3500, 0.0)
        return z[dx < -90]

    output = {}
    for name, z in [
        ("south", west(175)),
        ("station", west(0)),
        ("north", west(-175)),
        ("ridge", np.max([west(y) for y in range(125, 226, 10)], axis=0)),
    ]:
        z = z[np.argmax(z) + 1 :]
        assert z.size > 10
        for q in (0, 10):
            shape = np.maximum(0.0, z - np.percentile(z, q))
            output[f"{name}_{q}"] = (np.full(z.size, STEP), shape)
    return output


def flux(level, z, w, coefficient):
    depth = np.maximum(level - z, 0.0)
    return (
        coefficient * float(w @ depth**1.5),
        float(w @ depth),
        float(w[depth > 0].sum()),
    )


def control(train, profiles, total):
    prior = fit(train)
    ref = route(prior, total)["main-open"]
    results = {"prior": {"main": ref[0], "side": ref[1], "h": ref[2]}}
    h0 = prior["thresholds"]["open"]
    pairs = [r for r in train.values() if r["components"] == 2]
    median = float(np.median([r["parts"][1]["width"] for r in pairs]))

    def main(level):
        return discharge(level, prior["laws"]["main"]), level, 0.0, 0.0

    params = {}
    for name, (w, z) in {
        **profiles,
        "flat": (np.array([median]), np.array([0.0])),
    }.items():
        estimates = []
        for r in pairs:
            value = flux(r["level"] - h0, z, w, 1.0)[0]
            assert value > 0
            estimates.append(r["parts"][1]["flow"] / value)
        beta = float(np.median(estimates))
        params[name] = {
            "coefficient": beta,
            "free": FREE,
            "range": [min(estimates), max(estimates)],
            "width": float(w.sum()),
            "z_percentiles": np.percentile(z, [0, 5, 25, 50, 75, 95, 100]).tolist(),
        }
        for mode, k in [("effective", beta), ("ideal", FREE)]:

            def side(h, k=k, z=z, w=w):
                q, a, b = flux(h - h0, z, w, k)
                return q, h, a, b

            results[name + "_" + mode] = solve((main, side), total)
    return results, {"opening": h0, "training": list(train), "laws": params}


def run(source, target, boundary, cache, out):
    records = field(cache)
    all_records = combined(cache)
    profiles = terrain(source)
    params = {}
    for key, r in records.items():
        fold = r["fold"]
        train = {i: v for i, v in all_records.items() if str(season(v)) != fold}
        assert key not in train
        preds, s = control(train, profiles, r["flow"])
        assert abs(preds["prior"]["h"] - r["pred"]["main-open"]["h"]) < 1.0e-7
        r["pred"] = preds
        params[fold] = s
    scores = report(records)
    for k, r in scores["all"]["scores"].items():
        print(
            k,
            [
                round(r[v]["mae"], 3)
                for v in ("side", "h", "width", "area", "speed")
                if v in r
            ],
        )
    save(
        out / "gradient.json",
        {"results": scores, "trials": records, "parameters": params},
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
