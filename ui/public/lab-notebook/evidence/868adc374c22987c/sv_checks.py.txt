"""Prescribed subgroup, sensitivity and station-level uncertainty checks."""

import sys
from collections import defaultdict

import numpy as np

from sv_fold import panels, ready
from sv_score import METRICS, differences, small, tables
from sv_sources import read, save


def compact_rows(values):
    stations = []
    for part in values:
        if len(part):
            stations.append(part)
    if not stations:
        return {"n": 0}
    out = {"n": sum(map(len, stations)), "sites": len(stations)}
    for i, k in enumerate(METRICS):
        x = []
        for v in stations:
            valid = v[:, i][np.isfinite(v[:, i])]
            if len(valid):
                x.append(valid)
        if x:
            out[k] = [
                np.sqrt(np.mean([np.mean(a * a) for a in x])),
                np.median([np.median(abs(np.expm1(a))) for a in x]) * 100,
            ]
    return out


def subgroups(groups, names):
    pieces = defaultdict(lambda: defaultdict(list))
    focused = set(names)
    for g in groups:
        errors, _ = differences(g, g.forecast())
        for k, labels in g.classes.items():
            for label in np.unique(labels):
                for candidate, err in errors.items():
                    if candidate in focused or k == "extreme":
                        pieces[k + "_" + str(label)][candidate].append(
                            err[labels == label]
                        )
        outside = g.classes["extreme"] != "inside"
        for candidate in (
            "production",
            "outside_shallow",
            "outside_manning",
            "outside_single",
            "capped",
        ):
            pieces["outside"][candidate].append(errors[candidate][outside])
    return {
        k: {name: compact_rows(rows) for name, rows in methods.items()}
        for k, methods in pieces.items()
    }


def resample(by_site, name, rng):
    out = {}
    for key in METRICS:
        points = []
        details = {}
        for k, vals in sorted(by_site.items()):
            if vals["production"][key]["n"] == 0:
                continue
            a = vals["production"][key]
            b = vals[name][key]
            points.append([a["rmsle"], b["rmsle"], a["p50"], b["p50"]])
            delta = b["rmsle"] - a["rmsle"]
            details[k] = {
                "change": delta,
                "regression": b["rmsle"] > a["rmsle"] * 1.05,
                "win": delta < 0,
            }
        if not points:
            continue
        a, b, p, q = np.array(points).T
        n = len(points)
        idx = rng.integers(0, n, (4000, n))
        low = np.sqrt(np.mean(a[idx] ** 2, axis=1)) - np.sqrt(
            np.mean(b[idx] ** 2, axis=1)
        )
        gain = np.median(p[idx], axis=1) - np.median(q[idx], axis=1)
        out[key] = {
            "sites": n,
            "wins": sum(v["win"] for v in details.values()),
            "over_five": sum(v["regression"] for v in details.values()),
            "reduction": np.sqrt(np.mean(a * a)) - np.sqrt(np.mean(b * b)),
            "rmse_interval": np.quantile(low, [0.025, 0.975]).tolist(),
            "median_interval": np.quantile(gain, [0.025, 0.975]).tolist(),
            "per_site": details,
        }
    return out


def checks(stage):
    ready(stage)
    selected = read("choice")["best_challenger"]
    names = list(
        dict.fromkeys(["production", selected, "single", "robust", "curve", "weighted"])
    )
    sets, _ = panels(stage)
    unique, _ = panels(stage, True)
    rng = np.random.default_rng(292026)
    for year, groups in sets.items():
        scores = read("scores-" + year)
        stratified = subgroups(groups, names)
        boot = resample(scores["by_site"], selected, rng)
        quality = {"unique": small(tables(unique[year], names=names))}
        for i, label in enumerate(("flow", "area", "width")):
            for scale in (0.95, 1.05):
                factors = np.ones(3)
                factors[i] = scale
                quality[label + "_" + str(scale)] = small(
                    tables(groups, scales=factors, names=names)
                )
        save(
            "stress-" + year,
            {"subgroups": stratified, "quality": quality, "bootstrap": boot},
        )
        print(
            year,
            selected,
            "sites",
            boot["area"]["sites"],
            "changes",
            {
                k: [round(v["reduction"], 4), v["wins"], v["over_five"]]
                for k, v in boot.items()
            },
            flush=True,
        )


if __name__ == "__main__":
    checks(sys.argv[1])
