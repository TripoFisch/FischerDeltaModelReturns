"""Recheck unchanged controls, donor exclusions and the effect of direction."""

import sys
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import compare
from review import INLAND, ROOT, WEST, load, means

HERE = Path(__file__).resolve().parent
MODES = ("F", "M", "U")
ARMS = tuple(group + k for group in ("available", "withheld") for k in MODES)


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
    eligible = [m for m in MODES if all(gates[p + m]["pass"] for p in ("available", "withheld"))]
    flow = {}
    for s in WEST + INLAND:
        available = [c for c in results.values() if s in c["scores"]]
        flow[s] = {"rates": means([r["direction"]["flows"][s] for r in available])}
        for m in ARMS:
            changes = []
            for rec in available:
                series = rec["scores"][s]["bias"]
                for fold, ops in zip(rec["folds"], operator_rows(rec), strict=True):
                    if s not in fold["targets"] or fold["group"] != m[:-1]:
                        continue
                    change = ops[m[-1]]["changes"][s]
                    if "skipped" in fold["updates"][m[-1]]:
                        change = 0.0
                    changes.append(
                        {
                            "at_restart": change,
                            "late": series[m] - series["all"],
                            "abs_early": abs(change),
                            "abs_late": abs(series[m] - series["all"]),
                        }
                    )
            assert len(changes) == len(available)
            flow[s][m] = means(changes)
    return {"transfers": flow, "sites": bysite, "groups": groups, "gates": gates, "eligible": eligible}


def operator_rows(rec):
    ops = iter(rec["direction"]["operators"])
    for _ in rec["folds"]:
        yield {k: next(ops) for k in MODES}
    assert next(ops, None) is None


def cross_check(data):
    old = load(ROOT / "initialization.json")["records"]
    for day, rec in data["records"].items():
        for k in ("water", "issue", "warm_start", "restart", "first_score", "early", "late", "donors"):
            assert rec[k] == old[day][k]
        d = rec["direction"]
        for rates in d["flows"].values():
            assert min(rates.values()) >= 0 and rates["fraction"] <= 1.0 + 1e-8
            assert rates["exchange"] <= min(rates["arrival"], rates["departure"]) + 1.0e-6
        for past, row, ops in zip(old[day]["folds"], rec["folds"], operator_rows(rec), strict=True):
            for key in ("group", "targets", "donors"):
                assert row[key] == past[key]
            for key, field in ops.items():
                assert field["method"] == key and field["gap"] < 1.0e-8
                assert set(field["indices"]) == {d["channels"][s] for s in row["donors"]}
                for s in row["donors"]:
                    assert field["changes"][s] == rec["donors"][s]["difference"]
        for s, z in rec["scores"].items():
            assert z["n"] == old[day]["scores"][s]["n"]
            assert z["rmse"]["all"] == old[day]["scores"][s]["rmse"]["all"]


def main():
    # Reuse prior pairing and retrospective budget guards with new arm names.
    with patch.object(compare, "ARMS", ARMS), patch.object(compare, "summary", summary):
        if len(sys.argv) > 1:
            folder, archive = map(Path, sys.argv[1:])
            compare.assemble(folder, archive)
        else:
            folder = HERE
        data = load(folder / "initialization.json")
        compare.verify(data)
        cross_check(data)
    for key, g in data["summary"]["groups"].items():
        print(key, g["mean"])
    print("Pass both", data["summary"]["eligible"])


if __name__ == "__main__":
    main()
