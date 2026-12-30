"""Recompute depth contrasts and held-out proxy tests from samples.csv.

All concentrations and errors are in mg/L. Positive bias means overprediction.
The program never trains or scores the hydrodynamic model.
"""

from collections import defaultdict
import csv
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
import tomllib

import numpy as np

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT.parents[2] / "regions" / "sf-bay-delta" / "dsm2.toml"
SITES = {"11185185": "MAL", "11455420": "RVB", "11313315": "OH4", "11313431": "HOL", "11311300": "TRN"}
BEN = "11455780"


def fixed_rules():
    cfg = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    return {s["site"]: (s["relation"]["a"], s["relation"]["b"]) for s in cfg["sediment_checks"]}


def read_samples():
    with (ROOT / "samples.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(set(r["id"] for r in rows)) != len(rows):
        raise ValueError("Duplicate physical sample")
    result = defaultdict(list)
    for r in rows:
        t = datetime.fromisoformat(r["time"])
        r["day"] = (t - timedelta(hours=8)).date().isoformat()
        r["warm"] = 5 <= int(r["day"][5:7]) <= 10
        r["time"] = t
        r["lower"] = r["level"] == "lower"
        for key in ("usgs_fnu", "cdec", "ssc"):
            r[key] = float(r[key]) if r[key] else None
            if r[key] is not None and not 0 < r[key] < np.inf:
                raise ValueError("Invalid value")
        result[r["site"]].append(r)
    for data in result.values():
        data.sort(key=lambda r: r["time"])
    return result


def pairs(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["day"]].append(row)
    for values in groups.values():
        if len(values) == 2:
            upper, lower = sorted(values, key=lambda r: r["lower"])
            if not upper["lower"] and lower["lower"] and abs(upper["time"] - lower["time"]) <= timedelta(minutes=30):
                yield upper, lower


def depth(rows):
    paired = list(pairs(rows))
    if not paired:
        return dict(days=0)
    high, low = np.array([(u["ssc"], l["ssc"]) for u, l in paired]).T
    gaps = np.array([abs((u["time"] - l["time"]).total_seconds()) / 60 for u, l in paired])
    diff = low - high
    return dict(days=len(paired), median_gap_minutes=np.median(gaps), max_gap_minutes=np.max(gaps),
                deeper_higher=int(sum(diff > 0)), same=int(sum(diff == 0)), deeper_lower=int(sum(diff < 0)),
                median_upper=np.median(high), median_lower=np.median(low), median_difference=np.median(diff),
                p10_p90_difference=np.percentile(diff, [10, 90]).tolist(), median_abs_difference=np.median(abs(diff)),
                median_ratio=np.median(low / high))


def column(rows, key):
    return np.array([r[key] for r in rows], dtype=float)


def fit(train, key, vertical=False):
    """Log-log regression with mean multiplicative residual correction."""
    t, y = np.log10(column(train, key)), np.log10(column(train, "ssc"))
    x = [t, np.ones_like(t)]
    if vertical:
        x.append(column(train, "lower"))
    x = np.array(x).T
    coef, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
    if rank != len(coef):
        raise ValueError("Rank-deficient calibration")
    factor = np.mean(10 ** (y - x @ coef))
    return dict(slope=coef[0], intercept=coef[1], lower=coef[2] if vertical else 0., smear=factor)


def predict(data, key, p):
    return p["smear"] * 10 ** (p["slope"] * np.log10(column(data, key)) + p["intercept"]
                               + p["lower"] * column(data, "lower"))


def regional(rows, key, rule):
    a, b = rule
    return 10 ** (a * np.log10(column(rows, key)) + b)


def metrics(residual):
    return dict(bias=np.mean(residual), mae=np.mean(abs(residual)), rmse=np.sqrt(np.mean(residual ** 2)),
                mad=np.median(abs(residual - np.median(residual))))


def compare(rows, baseline, predictions):
    observed = column(rows, "ssc")
    base = baseline - observed
    days, dayindex = np.unique([r["day"] for r in rows], return_inverse=True)
    draws = np.random.default_rng(20261230).integers(len(days), size=(4000, len(days)))
    denominator = np.bincount(dayindex)[draws].sum(axis=1)
    out = dict(samples=len(rows), days=len(days), first=days[0], last=days[-1], regional=metrics(base))
    for label, values in predictions.items():
        err = values - observed
        delta = abs(err) - abs(base)
        boot = np.bincount(dayindex, weights=delta)[draws].sum(axis=1) / denominator
        out[label] = dict(**metrics(err), closer_samples=int(sum(delta < 0)), worse_samples=int(sum(delta > 0)),
                          closer_days=int(sum(np.bincount(dayindex, weights=delta) < 0)),
                          mae_change=np.mean(delta), mae_change_interval=np.percentile(boot, [2.5, 97.5]).tolist())
    return out


def transfer(groups, rules):
    train = [row for pair in pairs(groups[BEN]) if all(r["usgs_fnu"] for r in pair) for row in pair]
    if len(train) < 20:
        return dict(training_days=len(train) // 2, held_out={})
    models = {name: fit(train, "usgs_fnu", v) for name, v in (("pooled", False), ("by_depth", True))}
    held = {}
    for site, code in SITES.items():
        rows = [r for r in groups[site] if r["usgs_fnu"]]
        if len({r["day"] for r in rows}) < 5:
            held[code] = dict(samples=len(rows), eligible=False)
            continue
        ref = regional(rows, "usgs_fnu", rules[code])
        pred = {name: predict(rows, "usgs_fnu", p) for name, p in models.items()}
        held[code] = compare(rows, ref, pred)
        if code == "MAL":
            for level in ("upper", "lower"):
                indices = [i for i, r in enumerate(rows) if r["level"] == level]
                if indices:
                    held[code][level] = compare([rows[i] for i in indices], ref[indices],
                                                {name: p[indices] for name, p in pred.items()})
    return dict(training_days=len(train) // 2, models=models, held_out=held)


def california(rows, code, rule):
    paired = [r for r in rows if r["cdec"]]
    if len({r["day"] for r in paired}) != len(paired) or any(r["lower"] for r in paired):
        raise ValueError("Only one shallow sample per local day")
    unit = "NTU" if code in {"MAL", "RVB"} else "FNU"
    if any(r["unit"] != unit for r in paired):
        raise ValueError("Wrong CDEC unit")
    if len(paired) < 20:
        return dict(days=len(paired), eligible=False)
    half = len(paired) // 2
    train, test = paired[:half], paired[half:]
    if train[-1]["day"] >= test[0]["day"]:
        raise ValueError("Days overlap")
    ratio = np.median(column(train, "ssc") / regional(train, "cdec", rule))
    regression = fit(train, "cdec")
    out = dict(days=len(paired), unit=unit, median_ratio=ratio, model=regression, training_days=half,
               training_start=train[0]["day"], training_end=train[-1]["day"],
               unknown_or_late_lab_analysis=sum(not r["analyzed"] or r["analyzed"] >= test[0]["day"] for r in train))
    for name, subset in (("test", test), ("warm", [r for r in test if r["warm"]]),
                         ("cool", [r for r in test if not r["warm"]])):
        if subset:
            baseline = regional(subset, "cdec", rule)
            out[name] = compare(subset, baseline, dict(scaled=ratio * baseline,
                                                     refit=predict(subset, "cdec", regression)))
    return out


def run():
    rules = fixed_rules()
    groups = read_samples()
    return dict(rules=rules, paired_lab={s: depth(groups[s]) for s in [BEN, "11185185"]},
                usgs=transfer(groups, rules),
                cdec={code: california(groups[s], code, rules[code]) for s, code in SITES.items()})


if __name__ == "__main__":
    result = json.dumps(run(), indent=2, sort_keys=True, allow_nan=False)
    Path(sys.argv[1]).write_text(result + "\n", encoding="utf-8")
