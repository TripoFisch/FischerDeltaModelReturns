"""Protect the low section or constrain the shape using other field visits."""

import sys
from pathlib import Path

import numpy as np
from bounded import curve, season
from development import OLD
from identity import verify, write
from overflow import fit, route
from paired import combined
from parallel import model
from rating import fit_rating


def low_source(data):
    ordinary = [
        r
        for r in data.values()
        if r["components"] == 1
        and r["flow"] > 0
        and r["level"] is not None
        and r["level"] > 0
    ]
    q0 = max(r["flow"] for r in ordinary)
    q1 = min(r["flow"] for r in data.values() if r["components"] == 2)
    assert q0 < q1
    level = curve([(r["flow"], r["level"]) for r in ordinary])
    return ordinary, q0, q1, level


def anchors(high, q0, q1, level):
    top = high(q1)
    first = level(q0)
    stop = top["h"] < first or top["q"][0] < q0
    summary = {
        "q0": q0,
        "q1": q1,
        "lower": first,
        "upper": top["h"],
        "main_upper": top["q"][0],
        "blocked": stop,
    }
    if stop:
        return None, summary

    def predict(q):
        if q >= q1:
            v = high(q)
            return [v["h"], *v["q"]]
        if q <= q0:
            return [level(q), q, 0.0]
        f = (q - q0) / (q1 - q0)
        overflow = f * top["q"][1]
        return [first + f * (top["h"] - first), q - overflow, overflow]

    for anchor in (q0, q1):
        left = np.asarray(predict(anchor - 1.0e-7))
        right = np.asarray(predict(anchor + 1.0e-7))
        assert np.all(right >= left - 1.0e-9) and np.max(right - left) < 1.0e-5
    return predict, summary


def build(data):
    ordinary, q0, q1, level = low_source(data)
    high = fit(data)
    prior = fit_rating(data)[2]
    methods = {}
    details = {}
    for kind in ("box", "sparse", "smooth"):
        f, summary = anchors(model(data, kind)[0], q0, q1, level)
        details[kind] = summary
        if f:
            methods[kind] = f
    for kind in ("sparse", "smooth"):
        controlled, pars = model(data, kind, ordinary)
        assert controlled
        details[kind + "_all"] = pars

        def predict(q, fn=controlled):
            p = fn(q)
            return [p["h"], *p["q"]]

        methods[kind + "_all"] = predict

    def predict_all(q):
        baseline = route(high, q)["main-open"]
        pred = {name: f(q) for name, f in methods.items()}
        levels = prior(q)
        pred["open"] = [baseline[2], *baseline[:2]]
        pred["existing_join"] = [levels["joined"], None, None]
        pred["single_rating"] = [levels["reference"], None, None]
        for h, m, s in pred.values():
            assert np.isfinite(h)
            if s is not None:
                assert min(m, s) >= 0 and abs(m + s - q) < 1.0e-7
        return pred

    return predict_all, {"training": sorted(data), "fits": details}


def metrics(values):
    methods = sorted(set.intersection(*(set(r["pred"]) for r in values)))
    scores = {}
    for k in methods:
        v = np.array([r["pred"][k][0] - r["h"] for r in values])
        split = [
            abs(r["pred"][k][2] - r["side"])
            for r in values
            if r["side"] is not None and r["pred"][k][2] is not None
        ]
        scores[k] = {
            "stage_mae": float(np.mean(abs(v))),
            "stage_max": float(max(abs(v))),
            "stage_bias": float(np.mean(v)),
            "split_mae": float(np.mean(split)) if split else None,
            "n_split": len(split),
        }
    return {"n": len(values), "scores": scores}


def run(cache, out):
    verify(cache)
    data = combined(cache)
    _, low, high, _ = low_source(data)
    results = {}
    for k, tests in (("year", data), ("earlier", OLD)):
        records = {}
        folds = {}
        for i, r in tests.items():
            fold = str(season(r)) if k == "year" else "all"
            if fold not in folds:
                train = {j: v for j, v in data.items() if str(season(v)) != fold}
                folds[fold] = build(train)
            f, details = folds[fold]
            assert (
                i not in details["training"]
                and r["flow"] > 0
                and r["level"] is not None
            )
            records[i] = {
                "fold": fold,
                "q": r["flow"],
                "h": r["level"],
                "side": r["parts"][1]["flow"] if "parts" in r else None,
                "rating": r["rating"],
                "pred": f(r["flow"]),
            }
        values = list(records.values())
        groups = {"all": values}
        if k == "year":
            pairs = [r for r in values if r["side"] is not None]
            groups.update(
                single=[r for r in values if r["side"] is None],
                paired=pairs,
                nonpoor=[r for r in pairs if r["rating"] != "Poor"],
            )
        else:
            groups.update(
                low=[r for r in values if r["q"] <= low],
                gap=[r for r in values if low < r["q"] < high],
                high=[r for r in values if r["q"] >= high],
            )
        groups.update(
            {
                fold: [r for r in values if r["fold"] == fold]
                for fold in folds
                if fold != "all"
            }
        )
        scores = {name: metrics(rows) for name, rows in groups.items()}
        results[k] = {
            "records": records,
            "metrics": scores,
            "folds": {key: v[1] for key, v in folds.items()},
        }
        for name, q in scores.items():
            if name.isdigit():
                continue
            print(
                k,
                name,
                q["n"],
                {
                    z: [
                        round(b["stage_mae"], 4),
                        None if b["split_mae"] is None else round(b["split_mae"], 2),
                    ]
                    for z, b in q["scores"].items()
                },
            )
    write(out / "anchors.json", results)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
