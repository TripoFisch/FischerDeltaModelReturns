"""Check published aggregate evidence without private hydrodynamic archives."""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
SAMPLING = HERE.parent / "delta_channel_sampling_20261231"


def read(p):
    return json.loads(p.read_bytes())


def audit():
    receipt = read(HERE / "terminal-lock.json")
    prior = read(SAMPLING / "sealed.json")
    assert sorted(receipt["runs"]) == sorted(prior["runs"])
    paths = [HERE / "terminal.py", SAMPLING / "seal.py", SAMPLING / "sealed.json",
             HERE.parent / "delta_cross_site_20261231/receipt.json"]
    for path in paths:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == receipt["dependencies"][path.name]
    water = read(HERE / "water.json")
    for case, meta in receipt["runs"].items():
        assert all(prior["runs"][case][key] == meta[key] for key in ("issue", "end", "cache"))
        total = (meta["end"] - meta["issue"]) // 300
        assert total in (4032, 3984)
        v = water[case]
        assert math.isclose(v["external_m3"] - v["diversion_m3"] - v["seepage_m3"], v["excess_m3"],
                            rel_tol=0., abs_tol=total * 300 * meta["water_error_m3s"] + 1e-7)
        assert v["max_error_m3s"] == meta["water_error_m3s"] < 1e-6
        assert sum(q["intervals"] for q in v["directions"].values()) == total
        for name, info in meta["arms"].items():
            assert info["relative_residual"] < 1e-7
            assert abs(info["initial"] + info["incoming"] - info["exiting"] - info["final"]) < (
                info["initial"] + info["incoming"]) * 1e-7
            if name == "tag":
                assert info["initial"] == 0 and math.isclose(info["incoming"], v["external_m3"], rel_tol=1e-7)
                assert -1e-6 <= info["bounds"][0] <= info["bounds"][1] <= 1 + 1e-6
        for key, q in v["directions"].items():
            assert q["intervals"] == q["node_tag_more"]
            if key == "into_channel":
                assert q["q_m3s"] > 0 and math.isclose(q["tag"]["node"], 1.)
            if key == "toward_pump":
                assert q["q_m3s"] < 0
            for name in ("tag", "control", "fresh", "return"):
                for p, weight in meta["node_weight"].items():
                    recompute = weight * q[name]["node"] + (1 - weight) * q[name]["cell"]
                    assert math.isclose(recompute, q[name][p], abs_tol=1e-7)
    with (HERE / "source-errors.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({(r["site"], r["location"], r["case"]) for r in rows}) == 737
    assert all(int(r["hours"]) >= .8 * int(r["expected"]) for r in rows)
    data = read(HERE / "summary.json")
    for group, keep in {
        "all": lambda r: True, "TPP": lambda r: r["site"] == "TPP", "outside": lambda r: r["site"] != "TPP",
        "reserved": lambda r: r["cohort"] == "reserved",
        "common_qual": lambda r: r["qual"] != "", "common_hold": lambda r: r["hold"] != "",
    }.items():
        for loc, stats in data[group].items():
            subset = [r for r in rows if r["location"] == loc and keep(r)]
            assert len(subset) == stats["cases"] and len({r["site"] for r in subset}) == stats["sites"]
            assert sum(int(r["readings"]) for r in subset) == stats["readings"]
            for arm in ("control", "fresh", "return"):
                for metric, suffix in (("rms", ""), ("variation", "_var"), ("sustained", "_low"), ("bias", "_bias")):
                    expected = statistics.mean(float(r[arm + suffix]) for r in subset)
                    assert math.isclose(expected, stats[arm][metric], abs_tol=1e-9)
                for r in subset:
                    assert math.isclose(float(r[arm])**2, float(r[arm + "_var"])**2 + float(r[arm + "_low"])**2)
                for ref in ("hold", "qual"):
                    if ref in stats[arm]:
                        against = stats[arm][ref]
                        assert math.isclose(statistics.mean(float(r[ref]) for r in subset), against["rms"])
                        assert sum(float(r[arm]) < float(r[ref]) for r in subset) == against["wins"]
                assert sum(float(r[arm]) < float(r["control"]) for r in subset) == stats[arm]["wins"]
                assert sum(float(r[arm]) > 1.05 * float(r["control"]) for r in subset) == stats[arm]["losses_above_5pc"]
    for site in ("oct18", "nov02"):
        d = water[site]["directions"]["toward_pump"]
        assert d["intervals"] == 4032 and d["tag"]["channel"] == 0 and d["tag"]["node"] > .14
    assert data["all"]["channel"]["cases"] == 183 and data["common_qual"]["channel"]["cases"] == 12
    assert data["outside"]["channel"]["cases"] == 178
    assert not any(r["qual"] for r in rows if r["site"] == "TPP")
    assert all(row["control"] == row["fresh"] == row["return"]
               for row in rows if row["site"] != "TPP" and row["location"] == "channel")
    print("Verified terminal attribution, water signs, 24 budgets and 737 matched operator rows.")


if __name__ == "__main__":
    audit()
