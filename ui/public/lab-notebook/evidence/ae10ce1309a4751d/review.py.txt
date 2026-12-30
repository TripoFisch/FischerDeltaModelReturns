"""Independent public checks of archived observations, heat attribution and decisions."""

import json
import math
from pathlib import Path
from statistics import mean

WEST = ("MAL", "RVB", "BDL")
EAST = ("HOL", "OH4", "TRN")
DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
MODES = ("V", "S", "Q")
ALL = ("base", "L", *MODES)


def load(path):
    return json.loads(path.read_bytes())


def aggregated(rows, modes):
    return {method: mean(mean(r[method]["rmse"] for r in row.values()) for row in rows) for method in modes}


def summarize(d):
    w = d["water"]
    # Use the same data for every model in each reported date, station and region.
    groups = {"west": WEST, "inland": EAST}
    regions = {}
    for group, sites in groups.items():
        regions[group] = {}
        for band in w["lead"]:
            rows = {
                day: {k: r for k, r in v["metrics"][band].items() if k in sites}
                for day, v in w["issues"].items()
            }
            usable = [v for v in rows.values() if v]
            regions[group][band] = {
                "starts": {k: aggregated([v], ALL) for k, v in rows.items() if v},
                "station_starts": sum(map(len, usable)),
                "mean": aggregated(usable, ALL),
                # Exploratory signed residuals explain the direction of a warming.
                # They are never used by the registered decision below.
                "bias_by_start": {
                    day: {k: mean(r[k]["bias"] for r in row.values()) for k in ALL}
                    for day, row in rows.items()
                    if row
                },
                "bias": {k: mean(mean(r[k]["bias"] for r in row.values()) for row in usable) for k in ALL},
            }
    # Descriptive check on identical station-start pairs only. Distinct leads
    # contain different numbers of observations. Preserve the per-start weights.
    paired = {}
    for group, sites in groups.items():
        matches = []
        for item in w["issues"].values():
            a, b = (item["metrics"][part] for part in ("hour_1", "days_8_14"))
            row = {s: (a[s]["L"]["bias"], b[s]["L"]["bias"]) for s in sites if s in a and s in b}
            if row:
                matches.append(row)
        paired[group] = {
            "starts": len(matches),
            "station_starts": sum(map(len, matches)),
            "early": mean(mean(x[0] for x in row.values()) for row in matches),
            "late": mean(mean(x[1] for x in row.values()) for row in matches),
            "cold_early": sum(x[0] < 0 for row in matches for x in row.values()),
            "warm_late": sum(x[1] > 0 for row in matches for x in row.values()),
        }
    weather = d["wind_summary"]
    checks = {}
    sensitivity = {}
    for code in MODES:
        worse = []
        for date, case in w["issues"].items():
            for site, r in case["metrics"]["all"].items():
                if r[code]["rmse"] > 1.05 * r["L"]["rmse"]:
                    worse.append(
                        {"day": date, "station": site, "L": r["L"]["rmse"], "trial": r[code]["rmse"]}
                    )
        reg_ok = all(site["all"]["mean"][code] < site["all"]["mean"]["L"] for site in regions.values())
        wind_ok = all(weather[b]["mean"][code] < weather[b]["mean"]["L"] for b in ("day1", "all"))
        daily = w["lead"]["day_1"]["equal"]
        hold = w["common"]["all"]["equal"]
        tests = w["checks"][code]
        base_guard = max(
            max(tests["base"]["lead"].values()),
            max(tests["base"]["site"].values()),
            tests["base"]["september_rvb"],
        )
        conditions = {
            "regional": reg_ok,
            "wind": wind_ok,
            "day1": daily[code] < daily["L"],
            "water": tests["L"]["passed"],
            "fallback_safety": base_guard <= 1.05,
        }
        checks[code] = {
            "passes": all(conditions.values()),
            "conditions": conditions,
            "vs_holding": hold[code] - hold["hold"],
            "individual_losses_over_5pct": worse,
        }
        response = sensitivity[code] = {}
        for group, sites in groups.items():
            response[group] = {}
            for band in ("day1", "three_days", "week", "full"):
                log = [d["heat"][day][code]["periods"][band][s] for day in DAYS for s in sites]
                # Unlike forecast scores these require no station observations.
                response[group][band] = {k: mean(r[k] for r in log) for k in log[0]}
    return {"paired_bias_L": paired, "regions": regions, "decisions": checks, "local": sensitivity}


def same(a, b):
    assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-14), (a, b)


def audit(d, parent):
    originals = load(parent / "delta_temp_transfer_20261230/aligned.json")
    raw_wind = load(parent / "delta_temp_transfer_20261230/join.json")
    weather = load(parent / "delta_marine_air_20261230/join-scores.json")
    source = load(parent / "delta_marine_air_20261230/sources.json")
    shape = load(parent / "bay_montezuma_20261229/axis-dwr.json")
    w = d["water"]
    assert set(w["issues"]) == set(DAYS) == set(d["heat"]) == set(d["wind"])
    assert d["controls"] == {"aligned": True, "wind_raw": True}
    for k, v in w["issues"].items():
        ref = originals["issues"][k]
        assert v["meta"]["grid"] == shape["sha256"] and v["meta"]["mapped_channels"] == 551
        assert v["meta"]["forecast"] == source[k]["raw_digest"]
        for field in ("issue", "water", "cycle", "driver_sha256", "supported_h"):
            assert v["meta"][field] == ref["meta"][field]
        assert v["meta"]["ledger"]["L"]["digest"] == ref["meta"]["ledger"]["L"]["digest"]
        for row in v["meta"]["ledger"].values():
            assert 0 <= row["budget"]["relative_error"] < 1.0e-7 and -2 <= row["low"] <= row["high"] <= 45
        for weights in v["meta"]["weights"].values():
            same(sum(weights), 1.0)
            assert min(weights) >= 0 and len(weights) == 4
        for band, group in v["metrics"].items():
            assert group.keys() == ref["metrics"][band].keys()
            for site, scores in group.items():
                for key in ("base", "L", "hold"):
                    assert scores.get(key) == ref["metrics"][band][site].get(key)
                    assert scores.get(key) == raw_wind["issues"][k]["metrics"][band][site].get(key)
                assert all(s["n"] == scores["L"]["n"] and math.isfinite(s["rmse"]) for s in scores.values())
        for found in d["heat"][k].values():
            assert found["closure"] < 1e-9
            for group in found["periods"].values():
                for vals in group.values():
                    same(vals["sensible"] + vals["latent"], vals["net"])
        for b, stats in d["wind"][k]["speed"]["scores"]["1800"].items():
            for s, r in stats["sites"].items():
                check = weather[k]["wind_speed"]["scores"]["1800"][b]["sites"][s]
                assert (
                    r["n"] == check["n"]
                    and r.get("L") == check.get("current")
                    and r.get("site") == check.get("site")
                )
    for band, aggregate in d["wind_summary"].items():
        rows = []
        for date in DAYS:
            q = d["wind"][date]["speed"]["scores"]["1800"][band]
            rows.append({s: x for s, x in q["sites"].items() if x["n"] * 2 >= q["possible"]})
        assert sum(z["n"] for g in rows for z in g.values()) == aggregate["n"]
        for m, v in aggregated(rows, ("L", "site", *MODES)).items():
            same(v, aggregate["mean"][m])
    for side in ("lead", "common"):
        for band, record in w[side].items():
            rows = [
                {s: r for s, r in day["metrics"][band].items() if side == "lead" or "hold" in r}
                for day in w["issues"].values()
            ]
            assert sum(r["L"]["n"] for x in rows for r in x.values()) == record["n"]
            for m, v in aggregated([x for x in rows if x], ALL if side == "lead" else (*ALL, "hold")).items():
                same(v, record["equal"][m])
    for mode in MODES:
        for ref, check in w["checks"][mode].items():
            vals = [z[ref] - z[mode] for z in w["lead"]["all"]["starts"].values()]
            assert sum(z > 0 for z in vals) == check["wins"]
            stable = all(sum(vals) - x > 0 for x in vals)
            ratio = w["issues"]["09-18"]["metrics"]["all"]["RVB"]
            same(check["september_rvb"], ratio[mode]["rmse"] / ratio[ref]["rmse"])
            guard = max(
                max(v[mode] / v[ref] for v in w["stations"].values()),
                max(v["equal"][mode] / v["equal"][ref] for v in w["lead"].values()),
                check["september_rvb"],
            )
            assert check["passed"] == (stable and mean(vals) > 0 and check["wins"] >= 5 and guard <= 1.05)
    assert summarize(d) == d["summary"]


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    d = load(here / "results.json")
    audit(d, here.parent)
    print("Water", d["water"]["lead"]["all"]["equal"])
    print("Wind", d["wind_summary"]["all"]["mean"])
    print("Passed", [m for m, c in d["summary"]["decisions"].items() if c["passes"]])
