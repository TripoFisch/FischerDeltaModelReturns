"""Reaggregate and inspect the boundary checks using just public study records."""

import json
from math import isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
METHODS = ("constant", "solar", "both", "binned", "last")


def aggregate(rows):
    return {m: mean(v["errors"][m]["rmse"] for v in rows) for m in METHODS}


def summarize(records):
    outcome = {}
    for band in ("all", "first", "second"):
        days = {}
        for key, item in records.items():
            group = {k: r["scores"][band] for k, r in item["inputs"].items() if band in r["scores"]}
            if group:
                days[key] = group
        names = sorted({k for day in days.values() for k in day})
        sites = {k: aggregate([z[k] for z in days.values() if k in z]) for k in names}
        dates = {k: aggregate(list(z.values())) for k, z in days.items()}
        overall = {m: mean(v[m] for v in dates.values()) for m in METHODS}
        checks = {}
        for mode in METHODS[1:-1]:
            wins = sum(r[mode] < min(r["last"], r["constant"]) for r in dates.values())
            ratio = max(r[mode] / r["constant"] for r in sites.values())
            ok = wins >= 5 and overall[mode] < min(overall["constant"], overall["last"]) and ratio <= 1.05
            checks[mode] = {"wins": wins, "largest_ratio": ratio, "eligible": ok}
        outcome[band] = {
            "sites": sites,
            "dates": dates,
            "mean": overall,
            "checks": checks,
            "quarters": sum(v["n"] for z in days.values() for v in z.values()),
            "pairs": sum(map(len, days.values())),
        }
    return outcome


def verify(d):
    old = json.loads((HERE.parent / "delta_temp_cycles_20261230/rhythm.json").read_bytes())["records"]
    sources = json.loads((HERE.parent / "delta_temp_cycles_20261230/source.json").read_bytes())["boundaries"]
    prior = json.loads((HERE.parent / "delta_temp_transfer_20261230/aligned.json").read_bytes())["issues"]
    assert set(d["records"]) == set(old) == set(prior)
    for key, item in d["records"].items():
        ref = prior[key]["meta"]
        assert item["issue"] == ref["issue"] and item["water"] == ref["water"]
        assert item["end"] == item["issue"] + ref["supported_h"] * 3600
        assert set(item["inputs"]) == set(old[key])
        for k, row in item["inputs"].items():
            assert row["n"] == sources[key][k]["n"] and row["site"] == sources[key][k]["site"]
            assert 0 <= row["positive"] <= row["n"] and 0 <= row["observed_m3"] <= row["all_m3"] + 1.0e-5
            assert row["prior_n"] >= row["late_retrievals"] >= 0
            assert ("all" in row["scores"]) == (row["positive"] >= 48 and row["prior_n"] > 0)
            for band, score in row["scores"].items():
                assert score["n"] >= 48 and score["m3"] > 0
                if band == "all":
                    assert isclose(score["m3"], row["observed_m3"]) and score["n"] == row["positive"]
                assert set(score["errors"]) == set(METHODS)
                for err in score["errors"].values():
                    assert abs(err["bias"]) <= err["rmse"] + 1.0e-10 < 90
    assert summarize(d["records"]) == d["summary"]


if __name__ == "__main__":
    d = json.loads((HERE / "imports.json").read_bytes())
    verify(d)
    print(d["summary"]["all"])
