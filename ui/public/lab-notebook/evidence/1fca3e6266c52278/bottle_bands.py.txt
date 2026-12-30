"""Out-of-time, out-of-site prediction interval diagnostics for sediment bottles."""

import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from math import ceil, exp, log, sqrt
from pathlib import Path

import field
import numpy as np
from grain_audit import samples
from score import fixed_rules

POLICIES = ("analysis90", "analysis180", "analysis1", "collection90")
SOURCES = ("home", "elsewhere", "together", "method")
METHODS = ("absolute", "log", "root")
LAGS = {"analysis90": 90, "analysis180": 180, "analysis1": 1, "collection90": 90}


@dataclass(frozen=True)
class Visit:
    site: str
    day: date
    analyzed: date | None
    method: str
    unit: str
    pred: float
    y: float


def panel():
    matched = defaultdict(list)
    rules = fixed_rules()
    for r in samples():
        if not r["cdec"]:
            continue
        site = field.SITES[r["site"]]
        if r["unit"] != field.CDEC[site][1] or r["level"] != "upper":
            raise ValueError("Instrument")
        day = (datetime.fromisoformat(r["time"]) - 8 * field.HOUR).date()
        lab = date.fromisoformat(r["analyzed"]) if r["analyzed"] else None
        if lab and lab < day:
            raise ValueError("Analysis before collection")
        a, b = rules[site]
        pred = 10 ** (a * np.log10(float(r["cdec"])) + b)
        matched[site].append(
            Visit(site, day, lab, r["method"], r["unit"], float(pred), float(r["ssc"]))
        )
    train = []
    test = []
    for site in sorted(matched):
        rows = sorted(matched[site], key=lambda v: v.day)
        if len({v.day for v in rows}) != len(rows):
            raise ValueError("Duplicate")
        k = len(rows) // 2
        train.extend(rows[:k])
        test.extend(rows[k:])
    if len(train) != 91 or len(test) != 93:
        raise ValueError("Split changed")
    return train, test


def prior(train, target, scope, policy):
    cutoff = target.day - timedelta(days=LAGS[policy])
    chosen = []
    pending = 0
    for item in train:
        if item.unit != target.unit or item.day > cutoff:
            continue
        if scope == "home" and item.site != target.site:
            continue
        if scope in ("elsewhere", "method") and item.site == target.site:
            continue
        if scope == "method" and item.method != target.method:
            continue
        if not item.analyzed or item.analyzed > cutoff:
            pending += 1
            if policy != "collection90":
                continue
        chosen.append(item)
    return chosen, pending


def reference(v):
    return (v.pred / 2, v.pred * 2)


def error(pred, y, method):
    if method == "absolute":
        return abs(pred - y)
    if method == "log":
        return abs(log(y / pred))
    if method == "root":
        return abs(pred - y) / sqrt(pred)
    raise ValueError("Unknown scale")


def invert(pred, value, method):
    if method == "log":
        return (pred / exp(value), pred * exp(value))
    span = value * sqrt(pred) if method == "root" else value
    return (max(0.0, pred - span), pred + span)


def band(source, pred, method):
    if len(source) < 10:
        return None
    rank = ceil(0.8 * (len(source) + 1))
    radius = sorted(error(v.pred, v.y, method) for v in source)[rank - 1]
    return invert(pred, radius, method)


def outcome(bounds, truth):
    a, b = bounds
    if not (0 <= a <= b < np.inf):
        raise ValueError("Bounds")
    return (
        int(truth < a),
        int(truth > b),
        b - a,
        b - a + 10 * max(a - truth, 0.0, truth - b),
    )


def stats(rows):
    if not rows:
        return {"n": 0}
    x = np.array(rows)
    low, high = x[:, :2].sum(axis=0)
    return {
        "n": len(x),
        "below": int(low),
        "above": int(high),
        "coverage": 1 - (low + high) / len(x),
        "mean_width": x[:, 2].mean(),
        "mean_score": x[:, 3].mean(),
    }


def compare(test, train, scope, policy):
    past = [prior(train, t, scope, policy) for t in test]
    n = [len(p) for p, _ in past]
    index = [i for i, m in enumerate(n) if m >= 10]
    held = [test[i] for i in index]
    ranks = [
        (
            v.pred < min(x.pred for x in past[j][0])
            or v.pred > max(x.pred for x in past[j][0])
        )
        for v, j in zip(held, index, strict=True)
    ]
    fixed = [outcome(reference(v), v.y) for v in held]
    out = {
        "targets": len(test),
        "support": len(held),
        "possible_train_min_med_max": np.percentile(n, [0, 50, 100]).tolist(),
        "available_by_date_but_lab_late_or_unknown": sum(k for _, k in past),
        "used_despite_delay": sum(k for _, k in past)
        if policy == "collection90"
        else 0,
        "dates_with_such_cases": sum(k > 0 for _, k in past),
        "outside_exposure": sum(ranks),
        "paired_naive": stats(fixed),
        "methods": {},
    }
    seasons = {}
    for method in METHODS:
        results = [
            outcome(band(past[j][0], v.pred, method), v.y)
            for v, j in zip(held, index, strict=True)
        ]
        row = stats(results)
        row["outside_exposure"] = stats(
            [x for x, b in zip(results, ranks, strict=True) if b]
        )
        if len(results) > 1:
            delta = np.array(results)[:, 3] - np.array(fixed)[:, 3]
            row["largest_delta_omit_one"] = (delta.sum() - delta.min()) / (
                len(delta) - 1
            )
        by = {}
        for tick, v in zip(results, held, strict=True):
            season = "warm" if 5 <= v.day.month <= 10 else "cool"
            by.setdefault(season, []).append(tick)
        row["season"] = {k: stats(z) for k, z in by.items()}
        seasons[method] = by
        out["methods"][method] = row
    return out, seasons


def study():
    train, test = panel()
    sites = sorted({v.site for v in test})
    result = {"train": len(train), "test": len(test), "naive": {}, "experiments": {}}
    for site in sites:
        rows = [v for v in test if v.site == site]
        result["naive"][site] = stats([outcome(reference(v), v.y) for v in rows])
    for policy in POLICIES:
        comparisons = {}
        for scope in SOURCES:
            station = {}
            season = {m: defaultdict(list) for m in METHODS}
            for site in sites:
                held = [v for v in test if v.site == site]
                station[site], parts = compare(held, train, scope, policy)
                for name, by in parts.items():
                    for s, ticks in by.items():
                        season[name][s].extend(ticks)
            seasonal = {
                m: {s: stats(ticks) for s, ticks in bins.items()}
                for m, bins in season.items()
            }
            support = sum(v["support"] for v in station.values())
            qualifies = {}
            for m in METHODS:
                qualifies[m] = bool(
                    scope != "method"
                    and support >= 0.8 * len(test)
                    and all(
                        r["support"] >= 10
                        and r["methods"][m]["coverage"] >= 0.75
                        and r["methods"][m]["largest_delta_omit_one"] < 0
                        for r in station.values()
                    )
                    and all(
                        seasonal[m].get(s, {}).get("coverage", 0) >= 0.75
                        for s in ("warm", "cool")
                    )
                )
            comparisons[scope] = {
                "sites": station,
                "support": support,
                "seasons": seasonal,
                "stable": qualifies,
            }
        result["experiments"][policy] = comparisons
    result["retained"] = [
        (scope, m)
        for scope in SOURCES
        for m in METHODS
        if all(result["experiments"][p][scope]["stable"][m] for p in POLICIES[:2])
    ]
    return result


if __name__ == "__main__":
    result = study()
    with Path(sys.argv[1]).open("x") as f:
        f.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("qualified", result["retained"])
    for p, d in result["experiments"].items():
        print(p, [(scope, r["support"]) for scope, r in d.items()])
        if p == "analysis90":
            for scope, r in d.items():
                print(
                    scope,
                    {
                        k: [
                            v["support"],
                            v["outside_exposure"],
                            *[
                                round(v["methods"][m].get("coverage", -1), 3)
                                for m in METHODS
                            ],
                        ]
                        for k, v in r["sites"].items()
                    },
                )
