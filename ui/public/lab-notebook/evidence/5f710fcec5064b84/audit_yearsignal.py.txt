"""Check yearly support and verify the fixed direct-weather controls."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from records import finish, load

CORE = load(ROOT / "yearinputs.json")
METRICS = ("rmse", "mae", "hourly")


def components(raw):
    result = {}
    names = raw["methods"]
    assert names[:4] == ["hold", "confidence", "short", "direct"]
    assert raw["previous"] == CORE["arrays"]
    assert raw["records"].keys() == CORE["groups"].keys()
    daily = load(ROOT.parent / "bay_hybrid_20261228/extra-values-2024.json")
    assert daily["t"] == [v["start"] for v in CORE["clocks"]]
    for g, rows in raw["records"].items():
        scores = result[g] = {}
        for b, v in rows.items():
            assert 18 * v["n"] <= v["hours"] <= 24 * v["n"]
            scores[b] = {
                k: dict(zip(names, v[k], strict=True)) for k in (*METRICS, "bias")
            }
            for j in range(len(names)):
                assert abs(v["bias"][j]) <= v["mae"][j] + 1e-10 <= v["rmse"][j] + 2e-10
        for d in range(14):
            label = "day" + str(d + 1)
            for k, earlier in (
                ("confidence", "seasonal"),
                ("short", "short"),
                ("direct", "direct"),
            ):
                ix = daily["methods"].index(earlier)
                station = {daily["sites"].index(s) for s in CORE["groups"][g]}
                ref = [
                    r[j][d][ix]
                    for r in daily["errors"]
                    for j in station
                    if r[j][d][ix] is not None
                ]
                assert len(ref) == rows[label]["n"]
                assert (
                    abs(
                        math.sqrt(math.fsum(t * t for t in ref) / len(ref))
                        - scores[label]["rmse"][k]
                    )
                    < 1e-8
                )
        for key in ("n", "hours"):
            assert rows["all"][key] == sum(
                rows["day" + str(n)][key] for n in range(1, 15)
            )
            assert rows["week2"][key] == sum(
                rows["day" + str(n)][key] for n in range(8, 15)
            )
            for prefix in ("site_", "month_"):
                assert (
                    sum(v[key] for k, v in rows.items() if k.startswith(prefix))
                    == rows["all"][key]
                )
    assert (
        sum(rows["all"]["hours"] for rows in raw["records"].values()) == CORE["hours"]
    )
    return result


def decide(a, k):
    gates = {
        "core": all(
            a[b][q][k] < min(a[b][q]["hold"], a[b][q]["direct"])
            for b in ("all", "week2", "day14")
            for q in METRICS
        ),
        "spaced": a["spaced"]["rmse"][k]
        < min(a["spaced"]["rmse"]["direct"], a["spaced"]["rmse"]["hold"]),
        "worst": all(
            r["rmse"][k] <= 1.05 * r["rmse"]["direct"]
            for b, r in a.items()
            if b.startswith(("site_", "month_"))
        ),
        "omit": all(
            r["rmse"][k] < r["rmse"]["direct"]
            for b, r in a.items()
            if b.startswith("except_")
        ),
    }
    improved = sum(
        r["rmse"][k] < r["rmse"]["direct"]
        for b, r in a.items()
        if b.startswith("site_")
    )
    gates["sites"] = improved >= 4
    return {"number_better": improved, "passes": all(gates.values()), "checks": gates}


def judge(raw):
    groups = components(raw)
    report = {}
    for g, a in groups.items():
        report[g] = {
            "scores": {b: a[b] for b in ("all", "week2", "day14", "spaced")},
            "methods": {k: decide(a, k) for k in raw["methods"][4:]},
        }
    return report


def inspect(folder):
    raw = load(folder / "yearsignal.json")
    score = judge(raw)
    for g, group in CORE["groups"].items():
        assert set(raw["evidence"][g]) == set(group)
        assert all(0 <= value <= 142 for value in raw["evidence"][g].values())
        score[g]["adjusted"] = sum(raw["evidence"][g].values())
    return score


if __name__ == "__main__":
    finish("yearsignal", inspect)
