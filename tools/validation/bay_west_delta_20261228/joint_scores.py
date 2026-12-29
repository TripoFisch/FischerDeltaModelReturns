"""Check the deployment candidate in context, not just at the target gauges."""

import sys
from copy import deepcopy

import numpy as np
from bay_franks_20261228.score import PRIMARY

from common_west import CASES, DSJ
from compare_west import broad, evaluate_all, median, objective, pairs, relative, save

GROUPS = {
    "Suisun and west": [5, *range(11, 17)],
    "Sacramento and north": [6, 7, *range(17, 23)],
    "San Joaquin": [4, 8, 9, 40, 41, 42],
    "Western interior": [2, 3, 10, 23, 24],
    "South and central": [0, 1, *range(25, 40)],
}


def cohort(d, option, base):
    a = deepcopy(d)
    for c, dd in a.items():
        for b, scores in dd.items():
            for name, r in scores.items():
                r["prior"] = d[c][b][name][base]
                r[option] = d[c][b][name][option]
    return a


def summarize(r, trial, base):
    result = {}
    names = list(r[CASES[0]]["whole"])
    assert sorted(k for g in GROUPS.values() for k in g) == list(range(43))
    for c in CASES:
        assert list(r[c]["whole"]) == names
    for b in ("whole", "week2", "d14"):
        result[b] = {}
        for bucket, indices in {
            **GROUPS,
            "All": range(43),
            "Withheld": range(2, 10),
        }.items():
            rows = [(c, s, z) for c, s, z in pairs(r, b) if names.index(s) in indices]
            e = [relative(z, trial) for c, s, z in rows]
            counts = {
                a: sum(
                    z["hold"] is not None and z[a]["rmse"] < z["hold"]["rmse"]
                    for c, s, z in rows
                )
                for a in (base, trial)
            }
            result[b][bucket] = {
                "n": len(e),
                "hold": sum(z["hold"] is not None for c, s, z in rows),
                "wins": counts,
                "mean": float(np.mean(e)),
                "median": median(e),
                "worst": max(e),
                "best": min(e),
                "improved": sum(x < -1e-9 for x in e),
                "worse": sum(x > 1e-9 for x in e),
            }
    return result


def count(d, arm):
    return {
        k: {
            b: sum(
                r["eligible"]
                and r["hold"] is not None
                and r[arm]["rmse"] < r["hold"]["rmse"]
                for r in v[b].values()
            )
            for b in ["whole", "week2", "d14"]
        }
        for k, v in d.items()
    }


def changes(d, trial):
    result = {}
    for b in ("whole", "week2", "d14"):
        result[b] = []
        for c, s, r in pairs(d, b):
            if r["hold"] is None:
                continue
            old, h, new = [r[a]["rmse"] for a in ("prior", "hold", trial)]
            if (old < h) != (new < h):
                result[b].append([c, s, old, h, new])
    return result


def run(check=False):
    report, tide, _ = evaluate_all(
        "joint", ["arm", "both", "paired", "bounded", "edge"], check
    )
    r = {}
    d = report
    v = broad(report, "paired")
    v["summary"] = summarize(report, "paired", "prior")
    v["changes"] = changes(report, "paired")
    v["targets"] = {}
    for arm in ("both", "arm"):
        ref = "arm" if arm == "both" else "both"
        for compare_to in ("prior", ref):
            test = cohort(report, arm, compare_to)
            ts = deepcopy(tide)
            for c in tide:
                for band in report[c]:
                    for name, z in test[c][band].items():
                        z[arm] = d[c][band][name]["paired"]
                for s in tide[c]:
                    ts[c][s]["prior"] = tide[c][s][compare_to]
                    ts[c][s][arm] = tide[c][s]["paired"]
            v["targets"][arm + " over " + compare_to] = objective(test, ts, arm)
    v["pass"] = (
        v["broad"]
        and not v["bands"]["d14-held"]["losses"]
        and all(t["objective"] for t in v["targets"].values())
    )
    r["paired"] = v
    for mode in ("bounded", "edge"):
        for base in ("prior", "paired"):
            u = cohort(report, mode, base)
            x = broad(u, mode)
            x["summary"] = summarize(u, mode, base)
            x["changes"] = changes(u, mode)
            x["aug_better"] = all(
                relative(u["aug19"][b][s], mode, m) < 0
                for s in PRIMARY
                for b, m in [("whole", "rmse"), ("whole", "mae"), ("week2", "rmse")]
            )
            x["aug_dutch"] = relative(u["aug19"]["whole"][DSJ], mode)
            x["aug_held"] = median(
                relative(z, mode) for c, s, z in pairs(u, "whole", True) if c == "aug19"
            )
            x["pass"] = (
                mode == "bounded"
                and x["broad"]
                and x["aug_better"]
                and x["aug_dutch"] <= 0
                and x["aug_held"] < 0
            )
            r[mode + " over " + base] = x
    for k, z in r.items():
        print(
            k,
            z["pass"],
            z["summary"]["whole"]["All"],
            z.get("aug_held"),
            z.get("aug_dutch"),
        )
    save("joint-checks.json", r, check)
    save(
        "start-wins.json",
        {a: count(report, a) for a in ("prior", "paired", "bounded", "edge")},
        check,
    )


if __name__ == "__main__":
    run("--check" in sys.argv)
