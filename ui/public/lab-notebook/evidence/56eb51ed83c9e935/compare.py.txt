"""Independent early-state attribution check. Only the measurement step needs NumPy."""

import json
import sys
from contextlib import closing
from pathlib import Path
from statistics import mean

from review import DAYS, INLAND, ROOT, WEST, load, means

ARMS = ("availableD", "availableE", "withheldD", "withheldE")


def assemble(folder, archive):
    import numpy as np
    from measure import SITES, connect, digest, metrics, observations, readings

    old = load(ROOT / "results.json")["records"]
    results = {}
    with closing(connect(archive)) as db:
        for day in DAYS:
            record = load(folder / (day + "-early.json"))
            p = folder / (day + "-early.npz")
            assert digest(p) == record["arrays"]
            record["scores"] = {}
            with np.load(p, allow_pickle=False) as f:
                times = f["times"]
                assert tuple(f["sites"]) == tuple(SITES)
                assert times[0] == record["first_score"] and times[-1] == record["issue"]
                series = {k: f[k] for k in ("all", *ARMS)}
                for i, s in enumerate(SITES):
                    if s not in old[day]["paired"]:
                        continue
                    ids, y = observations(times, readings(db, s, times[0], times[-1]))
                    row = metrics(series, i, slice(None), ids, y)
                    record["scores"][s] = row
            results[day] = record
    report = {"records": results, "summary": summary(results)}
    verify(report)
    (folder / "initialization.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


def summary(results):
    groups = {}
    bysite = {}
    for s in WEST + INLAND:
        bysite[s] = means([v["scores"][s]["rmse"] for v in results.values() if s in v["scores"]])
    for name, sites in (("west", WEST), ("inland", INLAND), ("all", WEST + INLAND)):
        dated = {}
        for day, v in results.items():
            rows = [v["scores"][s]["rmse"] for s in sites if s in v["scores"]]
            dated[day] = means(rows)
        groups[name] = {"starts": dated, "mean": means(list(dated.values()))}
    gates = {}
    for m in ARMS:
        gain = {day: v["all"] - v[m] for day, v in groups["all"]["starts"].items()}
        omissions = {day: mean(v for d, v in gain.items() if d != day) for day in gain}
        improved = all(
            groups[region]["mean"][m] < groups[region]["mean"]["all"] for region in ("west", "inland")
        )
        wins = sum(x > 0 for x in gain.values())
        ratios = {s: v[m] / v["all"] for s, v in bysite.items()}
        rv = results["09-18"]["scores"]["RVB"]["rmse"]
        ratio = rv[m] / rv["all"]
        passed = (
            improved
            and wins >= 5
            and min(omissions.values()) > 0
            and max(ratios.values()) <= 1.05
            and ratio <= 1.05
        )
        gates[m] = {
            "wins": wins,
            "omissions": omissions,
            "both": improved,
            "ratios": ratios,
            "sept18_rvb": ratio,
            "pass": passed,
        }
    eligible = [m for m in ("D", "E") if all(gates[p + m]["pass"] for p in ("available", "withheld"))]
    return {"sites": bysite, "groups": groups, "gates": gates, "eligible": eligible}


def verify(report):
    assert set(report["records"]) == set(DAYS)
    controls = load(ROOT / "results.json")["records"]
    for day, v in report["records"].items():
        ref = controls[day]
        assert v["issue"] == ref["meta"]["issue"] and v["water"] == ref["meta"]["water"]
        assert v["restart"] == ref["meta"]["start"] + 25 * 3600
        assert v["restart"] < v["first_score"] == v["issue"] - 99 * 900
        assert set(v["scores"]) == set(ref["paired"])
        for s, score in v["scores"].items():
            earlier = ref["paired"][s]["late"]
            assert score["n"] == earlier["n"]
            for z in ("bias", "rmse"):
                assert score[z]["all"] == earlier[z]["all"]
                assert set(score[z]) == {"all", *ARMS}
            assert all(abs(score["bias"][m]) <= score["rmse"][m] + 1e-10 < 90 for m in ARMS)
        assert v["early"]["relative_error"] < 1e-7 and v["late"]["relative_error"] < 1e-7
        assert len(v["folds"]) == 4 and v["folds"][0]["group"] == "available"
        for s, x in v["donors"].items():
            if "difference" in x:
                assert v["warm_start"] <= x["first"] <= x["last"] <= v["restart"]
        for fold, targets in zip(v["folds"], (WEST + INLAND, *zip(WEST, INLAND, strict=True)), strict=True):
            assert set(targets) == set(fold["targets"])
            if fold["group"] == "withheld":
                assert set(fold["donors"]).isdisjoint(targets)
            else:
                assert set(targets) == set(WEST + INLAND)
            for method, x in fold["updates"].items():
                if "skipped" in x:
                    for s in targets:
                        if s in v["scores"]:
                            scores = v["scores"][s]["rmse"]
                            assert scores["all"] == scores[fold["group"] + method]
                else:
                    assert x["budget"]["relative_error"] < 1e-7 and x["relative_update_error"] < 1e-12
                    assert x["peak"] <= 3 and x["donors"] == len(fold["donors"])
    assert summary(report["records"]) == report["summary"]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        assemble(*map(Path, sys.argv[1:]))
    else:
        data = load(ROOT / "initialization.json")
        verify(data)
        for key, g in data["summary"]["groups"].items():
            print(key, g["mean"])
        print("Eligible for forecast study", data["summary"]["eligible"])
