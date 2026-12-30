"""Remove the measured area input from the terrain-width comparison."""

import json
import sys
from pathlib import Path

import numpy as np
import rasterio
from checksources import LIFT, SEC, load, save
from evidence import anchor
from fetch import digest
from wide import sample, width


def run(source, target, boundary, cache, out):
    priors = load(SEC, "parallel.json")
    cut = load(SEC, "road.json")
    scope = json.loads((out / "profiles.json").read_bytes())["observations"]
    assert (
        digest(source / "elevation.tif")
        == load(LIFT, "sources.json")["2011"]["sha256"]["elevation.tif"]
    )
    with rasterio.open(source / "elevation.tif") as im:
        raw, aff, crs = im.read(1), im.transform, im.crs
    _, point = anchor()
    results = {}
    for key, r in scope.items():
        group = priors[r["sample"]]
        row = group["records"][key]
        assert key not in group["fits"][row["fold"]]["training"]
        simulations = {}
        for mode, dy, theta in [
            ("nominal", r["offset"] or 0, 0),
            ("station", 0, 0),
            ("cw", r["offset"] or 0, -15),
            ("ccw", r["offset"] or 0, 15),
        ]:
            dx, z = sample(raw, aff, crs, point, dy, 3500, theta)
            lo = int(np.argmax(np.where(dx < 0, z, -np.inf)))
            hi = int(np.argmax(np.where(dx > 0, z, -np.inf)))
            variants = {}
            for shape in ("smooth", "sparse", "box", "measured"):
                if shape == "measured":
                    area = r["area"]
                    direct = None
                else:
                    p = row["pred"][shape]
                    area = sum(p["a"])
                    direct = sum(p["w"])
                for kind, ground in [
                    ("raw", z),
                    ("cut", np.where(abs(dx) < cut["width"] / 2, cut["floor"], z)),
                ]:
                    case = width(dx[lo : hi + 1], ground[lo : hi + 1], area)
                    unrestricted = width(dx, ground, area)
                    variants[shape + "_" + kind] = {
                        "terrain": case["width"],
                        "over": case["level"] >= float(min(z[lo], z[hi])),
                        "direct": direct,
                        "wide": unrestricted["width"],
                        "edge": unrestricted["edge"],
                        "input_area": area,
                    }
            simulations[mode] = variants
        results[key] = {
            "trials": simulations,
            "observed": r["width"],
            "area": r["area"],
            "sample": r["sample"],
            "flow": row["flow"],
        }
    low, high = priors["range"]
    stats = {}
    for group in ("earlier", "paired", "low", "gap", "high"):
        tests = [
            r
            for r in results.values()
            if r["sample"] == group
            or (
                r["sample"] == "earlier"
                and group
                == (
                    "low"
                    if r["flow"] <= low
                    else "high"
                    if r["flow"] >= high
                    else "gap"
                )
            )
        ]
        stats[group] = {}
        for mode in simulations:
            scores = {}
            for k in variants:
                rows = [v for v in tests if not v["trials"][mode][k]["over"]]
                errors = {
                    "n": len(rows),
                    "total": len(tests),
                    "edges": sum(v["trials"][mode][k]["edge"] for v in tests),
                }
                if rows:
                    for candidate in ("terrain", "wide", "direct"):
                        if candidate == "direct" and k.startswith("measured"):
                            continue
                        errors[candidate] = float(
                            np.mean(
                                [
                                    abs(v["observed"] - v["trials"][mode][k][candidate])
                                    for v in rows
                                ]
                            )
                        )
                scores[k] = errors
            stats[group][mode] = scores
        print(
            group,
            [
                (k, x["n"], round(x.get("terrain", -1)), round(x.get("direct", -1)))
                for k, x in stats[group]["nominal"].items()
                if k.endswith("_cut")
            ],
        )
    save(out / "stress.json", {"records": results, "results": stats})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
