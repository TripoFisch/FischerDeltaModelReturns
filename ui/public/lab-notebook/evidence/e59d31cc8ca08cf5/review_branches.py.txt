"""Recompute paired summaries from retained ledgers without private time series."""

import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_heat_origins_20261230"
sys.path.insert(0, str(PRIOR))
from review_origins import guard, near, read, times, verify_events

INLAND = ("HOL", "OH4", "TRN")
WEST = ("RVB", "MAL", "BDL")
GROUPS = {"all": WEST + INLAND, "inland": INLAND, "west": WEST}
GROUPS.update({s: (s,) for s in GROUPS["all"]})


def check_runs(row):
    assert row["cycle"] < row["issue"]
    for r in row["ledgers"].values():
        assert r["budget"]["relative_error"] < 1.0e-7 and len(r["hash"]) == 64
        for key in ("issue", "water"):
            assert r["source"][key] == row[key]
    assert set(row["interaction"]) == set(GROUPS["all"]) and all(v >= 0 for v in row["interaction"].values())


def compare(values, reference, mode):
    gains = [r[reference] - r[mode] for r in values]
    out = {
        "wins": sum(v > 1.0e-5 for v in gains),
        "ties": sum(abs(v) <= 1.0e-5 for v in gains),
        "gain": mean(gains),
    }
    low = min(mean(gains[:j] + gains[j + 1 :]) for j in range(len(gains)))
    out.update(minimum=low, passed=out["wins"] >= 5 and low > 0 and mean(gains) > 0)
    return out


def region(d, which, sites):
    rows = {}
    for k, case in d.items():
        matched = [row[which] for name, row in case["sites"].items() if name in sites]
        if not matched:
            continue
        rows[k] = {m: mean(x[m] for x in matched) for m in ("original", "sac", "vernalis", "both")}
    return {
        "mean": {m: mean(x[m] for x in rows.values()) for m in next(iter(rows.values()))},
        "both_vs_sac": compare(list(rows.values()), "sac", "both"),
        "both_vs_old": compare(list(rows.values()), "original", "both"),
        "ver_vs_old": compare(list(rows.values()), "original", "vernalis"),
        "both_vs_ver": compare(list(rows.values()), "vernalis", "both"),
    }


def diagnostic(folder):
    d = read(folder / "rivers.json")
    earlier = read(PRIOR / "retrospective.json")
    old = read(HERE.parent / "delta_heat_flux_20261230" / "imports.json")["records"]
    support = {}
    assert set(d) == set(earlier)
    for day, r in d.items():
        check_runs(r)
        prev = earlier[day]
        assert r["issue"] == prev["issue"] and set(r["sites"]) == set(prev["sites"])
        assert set(r["ledgers"]) == {"both", "vernalis"}
        for s, v in r["sites"].items():
            assert v["n"] == prev["sites"][s]["n"]
            for key in ("base", "pair"):
                assert min(v[key].values()) >= 0.0
                assert v[key]["original"] == prev["sites"][s][key]["original"]
                assert v[key]["sac"] == prev["sites"][s][key]["daily"]
        case = r["ledgers"]["both"]["source"]
        for key in ("sjr", "days"):
            assert case[key] == r["ledgers"]["vernalis"]["source"][key]
        assert case["sac"]["heat_J"] == prev["ledger"]["daily"]["heat"]["signed_J"]
        records = case["days"]
        assert len(records) == 14
        for record, inc in zip(records, case["sjr"]["heat_J"], strict=True):
            ok = record["hours"] >= 12 and record["coverage"] >= 0.8
            assert ok == (record["delta"] is not None)
            assert 0 <= record["coverage"] <= 1.0000001 and 0 <= record["hours"] <= 24
            if not ok:
                assert inc == 0
            else:
                assert inc * record["delta"] >= 0
        h = sum(x["hours"] for x in records)
        assert h == old[day]["inputs"]["sjr"]["positive"]
        support[day] = {"hours": h, "days": sum(x["delta"] is not None for x in records)}
    assert sum(x["n"] for case in d.values() for x in case["sites"].values()) == 50345
    output = {
        "support": support,
        "max_interaction": max(v for r in d.values() for v in r["interaction"].values()),
    }
    for key in ("base", "pair"):
        out = {k: region(d, key, s) for k, s in GROUPS.items()}
        for g, group in GROUPS.items():
            out[g]["passes"] = (
                out[g]["both_vs_sac"]["passed"]
                and out[g]["both_vs_old"]["passed"]
                and all(
                    out[s]["both_vs_sac"]["gain"] > 1.0e-5 and out[s]["both_vs_old"]["gain"] > 1.0e-5
                    for s in group
                )
            )
        output[key] = out
    output["joint"] = output["base"]["inland"]["passes"] and output["pair"]["inland"]["passes"]
    return output


def forecasts(folder):
    d = read(folder / "levels.json")
    prior = read(PRIOR / "levels.json")
    controls = ("base", "hold", "moving", "average", "coherence", "residual", "pair", "partition", "discount")
    times(d, prior, controls)
    assert d["lead"]["all"]["n"] == 50345
    ev = read(folder / "changes.json")
    verify_events(ev, d)
    for m, v in d["checks"].items():
        guard(d, m, v)
    records = {}
    for day, r in d["issues"].items():
        rec = r["meta"]
        check_runs(rec)
        ledger = rec["ledgers"]
        for trial in ledger.values():
            assert trial["source"]["cycle"] == rec["cycle"]
            assert trial["source"]["driver_sha256"] == rec["driver_sha256"]
        for mode, field in (("store", "storage"), ("banks", "surface")):
            assert ledger[mode]["source"][field] == ledger["combined"]["source"][field]
        water = ledger["store"]["source"]["storage"]
        assert 0 < water["active"] <= water["ports"] and water["volume_m3"] > 0 and water["relative"] < 1.0e-8
        assert (
            abs(water["store_J_m2"] - water["water_J_m2"] - water["air_J_m2"]) < 1.0e-8 * water["gross_J_m2"]
        )
        sky = ledger["banks"]["source"]["surface"]
        assert 0 < sky["sky"] < 1 and min(sky["positive"], sky["negative"]) > 0
        records[day] = max(rec["interaction"].values())
    summary = {"maximum_interaction": max(records.values())}
    for m in ("store", "banks", "combined"):
        solver = m + "_solver"
        base = d["checks"][solver]["base"]
        sites = sum(v < 1 for v in base["site"].values())
        both = all(
            d["regions"][group]["mean"][solver] < d["regions"][group]["mean"]["base"]
            for group in ("inland", "west")
        )
        physical = base["passed"] and sites >= 4 and both
        point = d["checks"][m]["passed"]
        events = ev["summary"][m]["passed"] and ev["summary"][m]["rmse"] < ev["summary"]["pair"]["rmse"]
        summary[m] = {
            "sites": sites,
            "both": both,
            "solver": physical,
            "station": point,
            "events": events,
            "passes": physical and point and events,
        }
    return summary


def delivery(folder):
    sources = read(folder / "delivery.json")
    parent = read(folder / "rivers.json")
    output = {}
    for group, records in sources.items():
        assert group in ("sjr", "drainage")
        assert set(records) <= set(parent)
        for d, r in records.items():
            assert r["water"] == parent[d]["water"] and r["issue"] == parent[d]["issue"]
            assert r["hours"] == parent[d]["supported_h"]
            if group == "sjr":
                near(r["volume_m3"], parent[d]["ledgers"]["both"]["source"]["sjr"]["volume"])
            l = r["ledger"]
            assert l["mass_start"] == 0 and r["volume_m3"] > 0
            assert abs(l["in"] / r["volume_m3"] - 1) < 1.0e-6 and r["relative"] < 1.0e-7
            near(r["relative"], abs(l["unaccounted"]) / r["volume_m3"])
            for x in r["stations"].values():
                assert -1.0e-6 <= x["mean"] <= x["peak"] + 1.0e-12 <= 1.001
                assert -1.0e-6 <= x["end"] <= x["peak"] + 1.0e-12
                assert (x["first"] is not None) == (x["peak"] > 0.01)
                if x["first"] is not None:
                    assert 0.25 <= x["first"] <= r["hours"]
        summary = output[group] = {"starts": len(records), "sites": {}}
        if not records:
            continue
        for s in GROUPS["all"]:
            stats = [r["stations"][s] for r in records.values()]
            hits = sum(x["peak"] > 0.01 for x in stats)
            summary["sites"][s] = {
                "dates": hits,
                "mean": mean(x["mean"] for x in stats),
                "maximum": max(x["peak"] for x in stats),
                "passes": hits >= 5 and len(records) == 7,
            }
    return output


if __name__ == "__main__":
    for name, function in (
        ("rivers-summary", diagnostic),
        ("decision", forecasts),
        ("delivery-summary", delivery),
    ):
        assert function(HERE) == read(HERE / (name + ".json"))
        print("Checked", name)
