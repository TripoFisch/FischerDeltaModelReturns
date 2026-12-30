"""Retrospective agreement between adjacent direct sediment samples at Freeport."""

import math
import sys
from collections import Counter
from pathlib import Path
from statistics import mean, median

from grain_audit import numerical
from river_sites import emit, exact, inventory
from visit_spread import SINGLE, collect

POWER = {"fixed": 0.0, "particle": 0.5, "relative": 1.0}


def select(visits):
    rows = []
    skips = Counter()
    for d, raw in sorted(visits.items()):
        v = sorted(raw, key=lambda r: r.t)
        if len(v) != 3:
            skips["count"] += 1
        elif v[-1].t - v[0].t > 300:
            skips["span"] += 1
        elif not v[0].t < v[1].t < v[2].t:
            skips["order"] += 1
        else:
            rows.append((d, tuple(r.value for r in v)))
    return rows, skips


def radius(v):
    return max(abs(v[1] - v[0]), abs(v[2] - v[0]))


def calibrate(examples, power):
    z = sorted(radius(v) / v[0] ** power for _, v in examples)
    pos = math.ceil((len(z) + 1) * 0.9)
    if pos > len(z):
        raise ValueError("Insufficient rank support")
    return {
        "median_factor": median(z),
        "upper_factor": z[pos - 1],
        "rank": pos,
        "power": power,
    }


def evaluate(examples, scale):
    if not examples:
        return {"n": 0}
    scores = []
    for _, v in examples:
        r = radius(v)
        factor = v[0] ** scale["power"]
        u = scale["upper_factor"] * factor
        scores.append(
            {
                "joint_coverage": float(r <= u),
                "mean_width": 2 * u,
                "mae": abs(scale["median_factor"] * factor - r),
                "interval_score": 2 * u + 20 * max(r - u, 0.0),
            }
        )
    return {"n": len(scores), **{k: mean(z[k] for z in scores) for k in scores[0]}}


def order(examples):
    return {
        k: {
            "first_to_other_mg_L": numerical([v[i] - v[0] for _, v in examples]),
            "higher": sum(v[i] > v[0] for _, v in examples),
            "lower": sum(v[i] < v[0] for _, v in examples),
            "equal": sum(v[i] == v[0] for _, v in examples),
        }
        for i, k in enumerate(["second", "last"], start=1)
    }


def assess(rows):
    half = len(rows) // 2
    train, valid = rows[:half], rows[half:]
    cutoff = median(v[0] for _, v in train)
    groups = {
        "all": valid,
        "low": [r for r in valid if r[1][0] <= cutoff],
        "high": [r for r in valid if r[1][0] > cutoff],
    }
    params = {name: calibrate(train, power) for name, power in POWER.items()}
    scores = {
        g: {key: evaluate(data, coef) for key, coef in params.items()}
        for g, data in groups.items()
    }
    base = scores["all"]["fixed"]
    guards = {}
    for key in POWER:
        if key == "fixed":
            continue
        main = scores["all"][key]
        checks = {
            "coverage": 0.85 <= main["joint_coverage"] <= 1.0,
            "broad": all(main[m] < base[m] for m in ("mae", "interval_score")),
            "halves": min(len(train), len(valid)) >= 30,
            "by_group": all(
                len(groups[g]) >= 10
                and scores[g][key]["interval_score"]
                <= scores[g]["fixed"]["interval_score"]
                for g in ("low", "high")
            ),
        }
        guards[key] = {"checks": checks, "all": all(checks.values())}
    return {
        "training_n": len(train),
        "training_end": train[-1][0],
        "comparison_start": valid[0][0],
        "comparison_end": valid[-1][0],
        "comparison_n": len(valid),
        "cutoff_mg_L": cutoff,
        "order_differences": order(rows),
        "training": params,
        "scores": scores,
        "guards": guards,
    }


def report(web):
    src, raw = inventory(web)
    groups, omit, _ = collect([r for r in raw if exact(r)])
    visits = groups[SINGLE]
    rows, discards = select(visits)
    forward = assess(rows)
    backward = assess([(d, v[::-1]) for d, v in rows])
    return {
        "source": src,
        "quality_exclusions": omit,
        "single_days": len(visits),
        "visit_exclusions": discards,
        "dates_kept": len(rows),
        "forward": forward,
        "reverse_within_visit": backward,
        "advance": {
            k: p["all"] and backward["guards"][k]["all"]
            for k, p in forward["guards"].items()
        },
    }


if __name__ == "__main__":
    result = report(Path(sys.argv[1]))
    emit(result, Path(sys.argv[2]))
    print(result["dates_kept"], result["visit_exclusions"], result["advance"])
    for name in ("forward", "reverse_within_visit"):
        data = result[name]
        print(name, data["training_end"], data["comparison_start"], data["cutoff_mg_L"])
        print(data["order_differences"], data["guards"])
        for g, s in data["scores"].items():
            print(g, s)
