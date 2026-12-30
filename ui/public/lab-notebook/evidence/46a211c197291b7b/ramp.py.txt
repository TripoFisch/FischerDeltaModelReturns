"""Test uniform banks by integrating vertical strips with no stage datum."""

import json
import math
import sys
from pathlib import Path

import numpy as np
from benches import D, P, checked
from score import save


def strips(y, b, c, h, r):
    p = max(y - h, 0.0)
    a = max(p - r, 0.0)
    if r == 0.0:
        return [b + c * (p > 0), b * y + c * p, b * y**P + c * p**P]
    return [
        b + c * min(p / r, 1.0),
        b * y + c * (p * p - a * a) / (2 * r),
        b * y**P + c * (p ** (P + 1) - a ** (P + 1)) / ((P + 1) * r),
    ]


def at(target, column, geometry):
    lo = 0.0
    hi = target / geometry[0] if column == 1 else (target / geometry[0]) ** (1 / P)
    for _ in range(56):
        mid = (lo + hi) / 2
        if strips(mid, *geometry)[column] < target:
            lo = mid
        else:
            hi = mid
    result = strips((lo + hi) / 2, *geometry)
    assert abs(result[column] - target) < 1e-6
    return result


def parameters(data):
    q, w, a = np.array([[v["flow"], v["width"], v["area"]] for v in data]).T
    m = np.sort(w)
    low = w <= m[np.argmax(np.diff(np.log(m)))]
    b = float(np.median(w[low]))
    k = float(np.exp(np.mean(np.log(q[low] / (b * (a[low] / b) ** P)))))
    rise = math.sqrt(q[low].max() * q[~low].min())
    rate_depth = (rise / (k * b)) ** (1 / P)
    fits = {}
    for tag, func in [("median", np.median), ("max", np.max)]:
        c = float(func(w[~low])) - b
        r = 2.0 * (a[~low].min() - a[low].max()) / (2 * b + c)
        assert c > 0 and r > 0
        shape = (b, c, a[low].max() / b, r)
        q0 = [at(float(value), 1, shape)[2] for value in a]
        scale = float(np.exp(np.mean(np.log(q / q0))))
        fits[tag] = (shape, scale)
        if tag == "median":
            fits["flow_step"] = ((b, c, rate_depth, 0.0), k)
            fits["flow_ramp"] = ((b, c, rate_depth, r), k)
    return fits


def predict(fits, data, q):
    values = {}
    for key, (shape, k) in fits.items():
        width, area, u = at(q / k, 2, shape)
        assert abs(u * k - q) < 1e-6
        values[key] = [width, area, q / area]
    x, w, a = np.array(sorted((t["flow"], t["width"], t["area"]) for t in data)).T
    assert np.all(np.diff(x) > 0)
    width = math.exp(np.interp(math.log(q), np.log(x), np.log(w)))
    area = (
        math.exp(np.interp(math.log(q), np.log(x), np.log(a)))
        * (q / np.clip(q, x.min(), x.max())) ** 0.6
    )
    values["piecewise"] = [width, area, q / area]
    return values, bool(q < x.min() or q > x.max())


def evaluate(rows, old):
    tests = {}
    folds = {}
    for year in ("1998", "2006", "2011"):
        train = {i: v for i, v in rows.items() if v["local"][:4] != year}
        assert list(train) == old["folds"][year]["training"]
        data = list(train.values())
        fits = parameters(data)
        folds[year] = fits
        for i, r in rows.items():
            if i in train:
                continue
            values, extrapolated = predict(fits, data, r["flow"])
            tests[i] = {
                "predicted": values,
                "extrapolation": extrapolated,
                "year": year,
            }
    metrics = {}
    for season in ("all", "1998", "2006", "2011"):
        bymodel = {}
        ids = [i for i, d in tests.items() if season in ("all", d["year"])]
        truth = np.array([old["tests"][i]["truth"] for i in ids])
        for name in next(iter(tests.values()))["predicted"]:
            estimates = np.array([tests[i]["predicted"][name] for i in ids])
            bymodel[name] = {
                "absolute": np.mean(abs(estimates - truth), axis=0).tolist(),
                "log": np.mean(abs(np.log(estimates / truth)), axis=0).tolist(),
            }
        metrics[season] = bymodel
    return {"folds": folds, "tests": tests, "metrics": metrics}


def replay(root, out):
    rows = json.loads((root / "sections.json").read_bytes())["records"]
    old = json.loads((root / "geometry.json").read_bytes())
    save(
        out,
        "ramps.json",
        {
            "all": evaluate(rows, old["all"]),
            "closure": evaluate(
                {i: r for i, r in rows.items() if checked(r)}, old["closure"]
            ),
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(D, Path(sys.argv[1]))
