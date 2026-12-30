"""Parallel branch-specific energy with an independent total and no target speed."""

import math
import sys
from pathlib import Path

import numpy as np
from bounded import season
from checksources import save
from evidence import G, field
from overflow import fit, route
from paired import combined
from parallel import branch_bed
from scipy.optimize import brentq


def solve(arms, total):
    def diff(h):
        return sum(a(h)[0] for a in arms) - total

    h = brentq(diff, -100, 100, xtol=1e-13)
    a, b = [arm(h) for arm in arms]
    assert abs(a[0] + b[0] - total) < 1.0e-7 and min(a[0], b[0]) >= 0
    return {
        "head": h,
        "main": a[0],
        "side": b[0],
        "h": a[1],
        "side_stage": b[1],
        "area": b[2],
        "width": b[3],
    }


def invert(shape, params, recovery):
    lower = min(params["bed"])

    def curve(h):
        k, a, w = shape(h)
        q = k * params["factor"]
        e = h + (recovery * (q / a) ** 2 / (2 * G) if a else 0.0)
        return e, q, a, w

    def arm(e):
        if e <= lower:
            return 0.0, e, 0.0, 0.0
        h = brentq(lambda z: curve(z)[0] - e, lower, e, xtol=1.0e-13) if recovery else e
        head, q, a, w = curve(h)
        assert abs(head - e) < 1.0e-7
        return q, h, a, w

    # Test both sides of each shelf as well as a 1 cm grid in the observed
    # stage range and a conservative extension above the highest survey.
    shelves = np.array(params["bed"])
    levels = np.unique(
        np.r_[
            np.arange(lower, 16.0, 0.01),
            shelves - 1.0e-7,
            shelves,
            shelves + 1.0e-7,
            100.0,
        ]
    )
    vals = np.array([curve(v)[:2] for v in levels])
    slope = np.diff(vals[:, 0]) / np.diff(levels)
    assert np.min(np.diff(vals[:, 1])) >= -1.0e-7
    return arm, float(np.min(slope))


def setup(train):
    params = fit(train)
    many = [r for r in train.values() if r["components"] == 2]
    methods = {}
    guards = {}
    for name in ("box", "smooth"):
        shapes = [branch_bed(many, j, name) for j in (0, 1)]
        for fraction in (0.0, 0.5, 1.0):
            label = f"{name}_{fraction}"
            branches = [invert(shape, p, fraction) for shape, p in shapes]
            guards[label] = [s for _, s in branches]
            if min(guards[label]) > 0:
                methods[label] = [b for b, _ in branches]
        bed = params["thresholds"]["open"]
        w = float(np.median([r["parts"][1]["width"] for r in many]))

        def crest(h, w=w, z=bed):
            d = max(h - z, 0.0) * 2 / 3
            return w * math.sqrt(G) * d**1.5, h, d * w, w if d > 0 else 0.0

        methods[name + "_ideal"] = [methods[name + "_0.0"][0], crest]

    def predict(q):
        a, b, h = route(params, q)["main-open"]
        results = {"prior": {"main": a, "side": b, "h": h}}
        for name, arms in methods.items():
            v = solve(arms, q)
            assert v["head"] < 16.0
            results[name] = v
        return results

    return predict, guards


def report(data):
    groups = {
        "all": list(data),
        "nonpoor": [k for k, v in data.items() if v["rating"] != "Poor"],
        "aligned": [k for k, v in data.items() if v["aligned"]],
        "poor": [k for k, v in data.items() if v["rating"] == "Poor"],
    }
    for y in sorted({v["fold"] for v in data.values()}):
        groups[y] = [k for k, v in data.items() if v["fold"] == y]
    results = {}
    for label, keys in groups.items():
        scores = {}
        names = set.intersection(*(set(data[k]["pred"]) for k in keys))
        for name in names:
            rows = [data[k] for k in keys]
            tests = [r["pred"][name] for r in rows]
            errors = {}
            for param, target in (
                ("h", "level"),
                ("side", "flow"),
                ("area", "area"),
                ("width", "width"),
                ("speed", "velocity"),
            ):
                if param not in tests[0] and not (
                    param == "speed" and "area" in tests[0]
                ):
                    continue
                x = [
                    r["level"] if target == "level" else r["parts"][1][target]
                    for r in rows
                ]
                y = [
                    (p["side"] / p["area"] if p["area"] > 0 else 0.0)
                    if param == "speed"
                    else p[param]
                    for p in tests
                ]
                delta = np.array(y) - x
                errors[param] = {
                    "mae": float(np.mean(abs(delta))),
                    "bias": float(np.mean(delta)),
                    "worst": float(np.max(abs(delta))),
                }
            scores[name] = errors
        results[label] = {"n": len(keys), "scores": scores}
    return results


def run(source, target, boundary, cache, out):
    samples = field(cache)
    data = combined(cache)
    fits = {}
    for i, r in samples.items():
        key = r["fold"]
        if key not in fits:
            train = {j: v for j, v in data.items() if str(season(v)) != key}
            f, params = setup(train)
            fits[key] = (f, {"training": sorted(train), "guards": params})
        f, info = fits[key]
        assert i not in info["training"]
        pred = f(r["flow"])
        for name in ("box", "smooth"):
            ref = r["pred"][name]
            assert abs(pred[name + "_0.0"]["side"] - ref["q"][1]) < 1.0e-7
            assert abs(pred[name + "_0.0"]["h"] - ref["h"]) < 1.0e-7
        r["pred"] = pred
    results = report(samples)
    for group in ("all", "nonpoor", "aligned"):
        print(
            group,
            {
                k: (round(v["side"]["mae"], 2), round(v["h"]["mae"], 4))
                for k, v in results[group]["scores"].items()
            },
        )
    save(
        out / "shared.json",
        {
            "results": results,
            "trials": samples,
            "folds": {k: v[1] for k, v in fits.items()},
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
