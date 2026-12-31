"""Verify original water identity and the matched stage and phase arithmetic."""
from __future__ import annotations

import csv
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SUGAR = HERE.parent / "delta_sugar_cut_20261231"
SPEED = 28.9841042
PERIOD = 360 * 60 / SPEED


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wrap(minutes):
    return (minutes + PERIOD/2) % PERIOD - PERIOD/2


def audit():
    issue = read(HERE / "levels-lock.json")
    station = read(HERE / "level-sources.json")
    assert issue["previous"] == digest(SUGAR / "hydro-lock.json")
    assert station["seal"] == digest(HERE / "levels-lock.json")
    assert station["sga"] == digest(SUGAR / "retrieval.json")
    assert len(station["responses"]) == 60 and len(station["metadata"]) == 5
    assert all(r["received"] > issue["sealed"] for r in station["responses"].values())
    assert len(issue["runs"]) == 6 and len(issue["positions"]) == 6
    earlier = read(SUGAR / "entrance-lock.json")["runs"]
    raw = read(HERE.parent / "bay_channels_20261229/case-inputs.json")
    for key, row in issue["runs"].items():
        assert row["source"] == digest(HERE / "surface.py")
        assert row["targets"] == (row["end"] - row["issue"]) // 900
        assert row["input"] == earlier[key]["cache"] == raw[f"hypothesis/{key}/{key}.cache"]["sha256"]
        assert all(row[k] == earlier[key][k] for k in ("issue", "end", "targets"))
        assert max(row["height_error_ft"].values()) < .001
        assert len(row["water"]) == 7 and all(len(row["water"][k]) == 64 for k in ("volume", "flow", "qext"))
    with (HERE / "heights.csv").open() as f:
        levels = list(csv.DictReader(f))
    seen = set()
    for r in levels:
        key = (r["station"], r["case"], r["method"])
        assert key not in seen
        seen.add(key)
        assert r["qualified"] == str(int(r["n"]) >= 24 and int(r["hours"]) >= .8 * int(r["expected"]))
        if int(r["n"]) >= 24:
            assert math.isclose(float(r["rms_ft"])**2, float(r["bias_ft"])**2 + float(r["demeaned_ft"])**2)
    for code, summary in read(HERE / "heights.json").items():
        data = defaultdict(dict)
        for row in levels:
            if row["qualified"] == "True" and code in ("all", row["station"]):
                data[(row["station"], row["case"])][row["method"]] = row
        assert len(data) == summary["starts"]
        assert sum(int(r["sturgeon"]["n"]) for r in data.values()) == summary["records"]
        for target in ("rms_ft", "demeaned_ft"):
            for ref, result in summary[target].items():
                own = "sturgeon_ends" if ref == "dsm2_ends" else "sturgeon"
                pairs = [(float(r[own][target]), float(r[ref][target])) for r in data.values() if ref in r]
                assert len(pairs) == result["n"]
                assert math.isclose(mean(a for a, b in pairs), result["sturgeon"])
                assert math.isclose(mean(b for a, b in pairs), result["reference"])
                assert sum(a < b for a, b in pairs) == result["wins"]
                assert sum(a < .95*b for a, b in pairs) == result["wins5"]
                assert sum(a > 1.05*b for a, b in pairs) == result["losses5"]
    full = read(HERE / "phase.json")
    for key, case in full.items():
        for test in case["common"].values():
            assert len({x["n"] for x in test["fits"].values()}) == 1
            allowed = all(fit["status"] == "ok" for fit in test["fits"].values())
            assert bool(test["comparison"]) == allowed
            for model, result in test["comparison"].items():
                errors = {}
                for variable, fit in test["fits"].items():
                    assert fit["qualified"] and fit["condition"] < 20
                    est = fit["estimates"]
                    assert min(row["amplitude"] for row in est.values()) >= (10 if variable == "flow" else .1)
                    errors[variable] = wrap(est[model]["peak_min"] - est["observed"]["peak_min"])
                    assert math.isclose(errors[variable], est[model]["error_min"], abs_tol=1e-8)
                local = wrap(errors["flow"] - errors["SGA"])
                assert math.isclose(local, result["flow_minus_local_min"], abs_tol=1e-8)
                assert result["flow_leads_local_30"] == (local < -30)
                assert result["controls_within_15"] == (max(abs(errors[k]) for k in ("OLD", "ORX")) < 15)
    print("Verified six paired water records, 60 stage responses, benchmark rows and shared-clock tests.")


if __name__ == "__main__":
    audit()
