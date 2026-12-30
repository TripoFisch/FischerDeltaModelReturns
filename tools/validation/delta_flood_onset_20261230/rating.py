"""Anchor low-flow curves at the same branch onset."""

import sys
from pathlib import Path

import numpy as np
from bounded import curve, season
from development import OLD, save
from overflow import discharge, fit, invert
from paired import combined


def fit_rating(train):
    params = fit(train)
    h = params["thresholds"]["open"]
    main, arm = [params["laws"][name] for name in ["main", "open"]]
    q = discharge(h, main)
    pairs = [(r["flow"], r["level"]) for r in train.values()]
    below = [(x, y) for x, y in pairs if 0 < x < q and 0 < y < h]
    assert len(below) > 4
    interpolation = curve([*below, (q, h)])
    reference = curve(pairs)
    slopes = {}
    for p in [1.0, 0.6]:
        a = np.array([q**p - x**p for x, y in below])
        b = np.array([h - y for x, y in below])
        m = float(np.dot(a, b) / np.dot(a, a))
        assert m > 0
        slopes[p] = m

    def forecast(x):
        stage = invert(x, main, arm)[2]
        result = {
            "original": stage,
            "reference": reference(x),
            "joined": interpolation(x) if x < q else stage,
        }
        for p, m in slopes.items():
            result[str(p)] = h + m * (x**p - q**p) if x < q else stage
        return result

    previous = None
    for x in sorted(
        [*np.geomspace(0.001, 7000, 100), q * (1 - 1e-9), q, q * (1 + 1e-9)]
    ):
        v = forecast(x)
        if previous is not None:
            assert all(v[k] + 1.0e-9 >= previous[k] for k in v)
        if x >= q:
            assert v["original"] == v["joined"] == v["0.6"] == v["1.0"]
        if abs(x / q - 1) < 2.0e-9:
            assert max(abs(v[k] - h) for k in ("joined", "0.6", "1.0")) < 1e-5
        previous = v
    return q, h, forecast


def run(cache, out):
    data = combined(cache)
    result = {}
    for label, tests in [("earlier", OLD), ("later", data)]:
        records = {}
        folds = {}
        for i, r in tests.items():
            key = "all" if label == "earlier" else season(r)
            if key not in folds:
                training = {j: v for j, v in data.items() if season(v) != key}
                assert i not in training
                folds[key] = fit_rating(training)
            q, h, predict = folds[key]
            records[i] = {
                "low": r["flow"] < q,
                "threshold": q,
                "stage_onset": h,
                "level": r["level"],
                "values": predict(r["flow"]),
            }
        scores = {}
        for key in ("all", "low", "high"):
            a = [
                x
                for x in records.values()
                if key == "all" or x["low"] == (key == "low")
            ]
            scores[key] = {
                "n": len(a),
                "mae": {
                    k: float(np.mean([abs(v["values"][k] - v["level"]) for v in a]))
                    for k in a[0]["values"]
                },
            }
        result[label] = {"records": records, "scores": scores}
        print(label, scores)
    save(out, "rating.json", result)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
