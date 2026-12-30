"""Independent review and signed heat accounting. Standard library only."""

import json
import math
from pathlib import Path
from statistics import mean

DAYS = ("08-19", "09-03", "09-18", "10-03", "10-18", "11-02", "11-19")
WEST = ("MAL", "RVB", "BDL")
INLAND = ("HOL", "OH4", "TRN")
LABELS = "RSDA"
MODES = ("all", "blend", "bulk")
ROOT = Path(__file__).resolve().parent


def load(p):
    return json.loads(p.read_bytes())


def close(x, y):
    assert math.isclose(x, y, rel_tol=1.0e-10, abs_tol=1.0e-10), (x, y)


def effects(a):
    # These are paired model interventions, not measurements of heat flux.
    out = {}
    for tag in LABELS:
        shifts = []
        for order in (LABELS, LABELS[::-1]):
            i = order.index(tag)
            before = order[:i] if i else "neutral"
            after = order[: i + 1] if i < 3 else "all"
            shifts.append(a[after] - a[before])
        out[tag] = mean(shifts)
        out[tag + "_order_gap"] = abs(shifts[0] - shifts[1])
    close(sum(out[t] for t in LABELS), a["all"] - a["neutral"])
    return out


def account(v):
    first, last = v["early"], v["late"]
    initial = v["initial_bias"]
    # initial_bias is uniform T0 minus measured first-window mean.
    out = {
        "initial_bias": initial,
        "early_bias": first["bias"]["all"],
        "late_bias": last["bias"]["all"],
        "observed_change": v["observed_change"],
    }
    for label in MODES:
        out[label] = last["rmse"][label]
        out["late_bias_" + label] = last["bias"][label]
    start = effects(first["bias"])
    end = effects(last["bias"])
    for m in LABELS:
        out[m] = end[m]
        out[m + "_growth"] = end[m] - start[m]
        out[m + "_order_gap"] = end[m + "_order_gap"]
    out["neutral_drift"] = last["bias"]["neutral"] - initial + v["observed_change"]
    out["bias_change"] = out["late_bias"] - out["early_bias"]
    out["modeled_change"] = out["bias_change"] + v["observed_change"]
    for tag in ("initial", "river", "surface"):
        out[tag + "_response"] = last["bias"][tag] - last["bias"]["all"]
    close(
        out["late_bias"],
        out["initial_bias"] - out["observed_change"] + out["neutral_drift"] + sum(out[m] for m in LABELS),
    )
    return out


def means(values):
    return {k: mean(x[k] for x in values) for k in values[0]}


def analyze(records):
    rows = {d: {s: account(v) for s, v in rec["paired"].items()} for d, rec in records.items()}
    groups = {}
    for name, sites in (("west", WEST), ("inland", INLAND), ("all", WEST + INLAND)):
        by_start = {}
        n = 0
        for d, items in rows.items():
            r = [v for s, v in items.items() if s in sites]
            if r:
                n += len(r)
                by_start[d] = means(r)
        groups[name] = {"pairs": n, "dates": by_start, "mean": means(list(by_start.values()))}
    per_site = {
        s: means([row[s] for row in rows.values() if s in row])
        for s in WEST + INLAND
        if any(s in row for row in rows.values())
    }
    gates = {}
    for k in ("blend", "bulk"):
        diff = {day: v["all"] - v[k] for day, v in groups["all"]["dates"].items()}
        omitted = {day: mean(v for d, v in diff.items() if d != day) for day in diff}
        ratios = {s: v[k] / v["all"] for s, v in per_site.items()}
        r = rows.get("09-18", {}).get("RVB")
        safeguard = r[k] / r["all"] if r else None
        wins = sum(x > 0 for x in diff.values())
        both = all(groups[z]["mean"][k] < groups[z]["mean"]["all"] for z in ("west", "inland"))
        ok = (
            both
            and wins >= 5
            and min(omitted.values()) > 0
            and len(diff) == 7
            and len(ratios) == 6
            and max(ratios.values()) <= 1.05
            and safeguard is not None
            and safeguard <= 1.05
        )
        gates[k] = {
            "wins": wins,
            "omissions": omitted,
            "ratios": ratios,
            "both": both,
            "sept18_rvb": safeguard,
            "follow_up": ok,
        }
    return {"groups": groups, "sites": per_site, "gates": gates}


def review(d):
    earlier = load(ROOT.parent / "delta_travel_heat_20261230/audit.json")["eligible"]
    origin = load(ROOT.parent / "delta_heat_regions_20261230/results.json")["water"]["issues"]
    assert set(d["records"]) == set(DAYS)
    for day, v in d["records"].items():
        meta = v["meta"]
        assert meta["water"] == earlier[day]["water"]
        assert meta["issue"] == earlier[day]["issue"] == origin[day]["meta"]["issue"]
        assert meta["budgets"]["all"] == earlier[day]["budgets"]["warm"]
        assert meta["issue"] - meta["start"] == (172 if day == "11-19" else 168) * 3600
        assert set(v["exposure"]["budgets"]) == {"blend", "bulk"}
        assert set(meta["budgets"]) == {
            "all",
            "neutral",
            "R",
            "RS",
            "RSD",
            "A",
            "AD",
            "ADS",
            "initial",
            "river",
            "surface",
        }
        assert 0 <= meta["neutral_drift"] < 0.0001
        for info in (meta, v["exposure"]):
            for ledger in info["budgets"].values():
                assert 0 <= ledger["relative_error"] < 1e-7
        assert set(v["counts"]) == set(WEST + INLAND)
        assert set(v["paired"]) == {s for s, ns in v["counts"].items() if min(ns) >= 75}
        for s, p in v["paired"].items():
            assert min(v["counts"][s]) >= 75 and max(v["counts"][s]) <= 100
            for z in ("early", "late"):
                r = p[z]
                assert r["n"] == v["counts"][s][int(z == "late")]
                for m, err in r["rmse"].items():
                    assert math.isfinite(err) and err + 1e-10 >= abs(r["bias"][m])
            expected = origin[day]["metrics"]["hour_1"].get(s, {}).get("L")
            assert p["hour_1"] == expected
            assert abs(account(p)["neutral_drift"]) <= meta["neutral_drift"] + 1e-5
    assert analyze(d["records"]) == d["summary"]


if __name__ == "__main__":
    d = load(ROOT / "results.json")
    review(d)
    for group, row in d["summary"]["groups"].items():
        print(
            group,
            row["pairs"],
            {
                k: round(row["mean"][k], 4)
                for k in (
                    *MODES,
                    "early_bias",
                    "late_bias",
                    "initial_response",
                    "river_response",
                    "surface_response",
                )
            },
        )
    print("Follow up", [m for m, v in d["summary"]["gates"].items() if v["follow_up"]])
