"""Standard-library recomputation of paired forecast safeguards and donor checks."""

import json
import math
from pathlib import Path
from statistics import mean

DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
WEST = ("MAL", "RVB", "BDL")
INLAND = ("HOL", "OH4", "TRN")
HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "delta_heat_flux_20261230"


def load(path):
    return json.loads(path.read_bytes())


def summarize(records, arms):
    """Give each measured station one vote in a date and each start one vote."""
    groups = {"west": WEST, "inland": INLAND, "all": WEST + INLAND}
    out = {}
    for region, sites in groups.items():
        dated = {}
        for day, group in records.items():
            subset = [v for s, v in group.items() if s in sites]
            if subset:
                dated[day] = {name: mean(rec[name]["rmse"] for rec in subset) for name in arms}
        out[region] = {"starts": dated, "mean": {m: mean(v[m] for v in dated.values()) for m in arms}}
    return out


def decisions(d):
    forecast = d["forecast"]
    arms = tuple(forecast["lead"]["all"]["equal"])
    warm = summarize(d["warm"], arms)
    full = summarize({day: r["metrics"]["all"] for day, r in forecast["issues"].items()}, arms)
    checks = {}
    for arm in arms[1:]:
        incoming = forecast["checks"][arm]
        both = all(
            window[side]["mean"][arm] < window[side]["mean"]["base"]
            for window in (warm, full)
            for side in ("west", "inland")
        )
        rv = d["warm"]["09-18"]["RVB"]
        safe = rv[arm]["rmse"] / rv["base"]["rmse"]
        sites = sum(v[arm] < v["base"] for v in forecast["stations"].values())
        passed = incoming["passed"] and both and safe <= 1.05 and sites >= 4
        checks[arm] = {
            "both_regions_warm_and_forecast": both,
            "better_sites": sites,
            "warm_rvb_ratio": safe,
            "pass": passed,
        }
    passed = all(m in checks and checks[m]["pass"] for m in ("C", "W"))
    return {"warm": warm, "forecast": full, "conditions": checks, "joint_followup": passed}


def verify_record(meta, day, old, prior):
    assert meta["issue"] == old["issue"] and meta["water"] == old["water"]
    assert meta["full_h"] == prior["meta"]["full_h"]
    for mode, record in meta["runs"].items():
        assert record["early"] == old["early"]
        assert record["budget"]["relative_error"] < 1e-7
        assert record["water"] == old["water"] and record["restart"] == old["restart"]
        if mode == "base":
            assert record["control"] == prior["meta"]["ledger"]["base"]["sha256"]
            continue
        index = int(mode[-1]) + 1 if mode[-1].isdigit() else 0
        assert record["donors"] == old["folds"][index]["donors"]
        if index:
            assert record["omit"] == old["folds"][index]["targets"]
            assert set(record["omit"]).isdisjoint(record["donors"])
        else:
            assert not record["omit"]
        assert record["gap"] < 1e-8 and record["change"]["peak"] <= 3
        assert record["change"]["relative_update_error"] < 1.0e-12
        for s, v in record["terms"].items():
            assert v["input"] == old["donors"][s]["difference"]
            assert 0 <= v["stable"] <= 1 and 0 <= v["retained"] <= 1
            weight = {"U": 1.0, "Q": v["stable"], "C": v["stable"] * v["retained"]}[mode[0]]
            assert weight == v["direct"]
            assert math.isclose(
                v["adjusted"], weight * v["input"] + (1.0 - weight) * v["independent"], abs_tol=1.0e-12
            )
            assert old["donors"][s]["last"] <= record["restart"]


def verify(d):
    f = d["forecast"]
    early = load(OLD / "initialization.json")["records"]
    controls = load(OLD / "river.json")
    assert set(f["issues"]) == set(DAYS) == set(d["warm"])
    methods = tuple(f["lead"]["all"]["equal"])
    assert methods in (("base", "U", "Q", "C"), ("base", "U", "Q", "C", "W"))
    for day, v in f["issues"].items():
        old = early[day]
        prior = controls["issues"][day]
        verify_record(v["meta"], day, old, prior)
        assert len(v["meta"]["runs"]) == (7 if "W" in methods else 4)
        assert set(d["warm"][day]) == set(old["scores"])
        for site, row in d["warm"][day].items():
            for mode, ref in (("base", "all"), ("U", "availableU")):
                assert row[mode]["n"] == old["scores"][site]["n"]
                for stat in ("rmse", "bias"):
                    assert row[mode][stat] == old["scores"][site][stat][ref]
        for band, sites in v["metrics"].items():
            assert set(sites) == set(prior["metrics"][band])
            for site, r in sites.items():
                o = prior["metrics"][band][site]
                assert r["base"] == o["base"] and r.get("hold") == o.get("hold")
                assert all(
                    row["n"] == o["base"]["n"] and abs(row["bias"]) <= row["rmse"] + 1.0e-9 < 90
                    for row in r.values()
                )
    for side in ("lead", "common"):
        for band, row in f[side].items():
            records = {
                day: {s: r for s, r in v["metrics"][band].items() if side == "lead" or "hold" in r}
                for day, v in f["issues"].items()
            }
            expected = summarize(records, tuple(row["equal"]))["all"]
            assert expected["mean"] == row["equal"] and expected["starts"] == row["starts"]
            assert row["n"] == sum(r["base"]["n"] for v in records.values() for r in v.values())
    for arm, guard in f["checks"].items():
        gains = [v["base"] - v[arm] for v in f["lead"]["all"]["starts"].values()]
        wins = sum(y > 0 for y in gains)
        rv = f["issues"]["09-18"]["metrics"]["all"]["RVB"]
        station = max(v[arm] / v["base"] for v in f["stations"].values())
        lead = max(v["equal"][arm] / v["equal"]["base"] for v in f["lead"].values())
        assert rv[arm]["rmse"] / rv["base"]["rmse"] == guard["september_rvb"]
        assert wins == guard["wins"]
        assert guard["passed"] == (
            wins >= 5
            and min(sum(gains) - v for v in gains) > 0
            and max(station, lead, guard["september_rvb"]) <= 1.05
        )
    assert d["summary"] == decisions(d)


if __name__ == "__main__":
    d = load(HERE / "results.json")
    verify(d)
    for when in ("warm", "forecast"):
        print(when, d["summary"][when]["all"]["mean"])
    print("Joint follow up", d["summary"]["joint_followup"])
