"""The Buoy 10 screens use local agency files only for a full re-extraction."""

from datetime import date
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[2] / "tools/validation/buoy10_20261227"


def saved(name):
    return json.loads((HERE / name).with_suffix(".json").read_bytes())


def test_agency_coverage_and_frozen_decisions():
    inventory = saved("inventory")
    assert set(inventory["washington"]) == set(map(str, range(2014, 2026)))
    assert sum(v["aug1_21"]["included"] for v in inventory["washington"].values()) == 209
    assert sum(v["positive"] for v in inventory["oregon"].values()) == 177
    assert inventory["oregon"]["2024"]["kind"] == "sampled anglers"
    assert all(r["september_over_august"] < 1 < r["season_ratio"] for r in saved("timing")["years"].values())
    assert not saved("timing")["support"]
    assert not any(s["passed"] for s in saved("weeks").values())
    assert not saved("temperature")["supported"]
    assert all(p["groups"][1]["years"] == [2023] for p in saved("temperature")["per_lead"])
    assert saved("tide")["passed"]
    for species, record in saved("tide-catch").items():
        assert len(record["leads"]) == 14
        conditions = []
        for period, limit in (("leads", 1.05), ("bands", 0.95)):
            for summary in record[period]:
                for group in summary["groups"]:
                    best = min(group[k]["weighted"] for k in ("flat", "week"))
                    conditions.append(
                        len(group["years"]) >= 2
                        and group["n"] >= 20
                        and group["tide"]["weighted"] <= limit * best
                    )
        assert all(conditions) == record["passed"] == (species == "chinook")


def test_distinguish_kept_zero_and_no_sample(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import intake
    import timing

    row = ["1-Aug", "6", "12", "0", "0", ""]
    assert intake.classify(row, False) == "included"
    assert intake.classify(row, True) == "stratum"
    for note in (
        "No sampling",
        "Coho only",
        "Charters",
        "Closed",
        "Includes N. Jetty",
        "reported to enforcement",
    ):
        assert intake.classify([*row[:-1], note], False) != "included"
    for unknown in ("", "1*", "No Sample", "Retention closed"):
        assert intake.classify(row[:3] + [unknown] + row[4:], False) != "included"
    assert intake.fish_date(2025, "Aug. 9") == intake.fish_date(2025, "09-Aug")
    assert timing.month([dict(anglers=20, x=1), dict(anglers=80, x=2)], "x") == 3
    assert timing.halfway([dict(day=1, n=0)], lambda item: item["n"]) is None


def test_no_future_heights_or_catches_can_train(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import rates
    import tide

    target = date(2023, 8, 21)
    assert rates.heat_input(target, 14) == date(2023, 8, 4)
    times = np.arange(50 * 24, dtype=np.int64) * tide.HOUR
    values = np.cos(times / 7000)
    cutoff = 32 * tide.DAY
    a = tide.predicted_range(times, values, cutoff + 14 * tide.DAY, 14)
    values[times >= cutoff] = 1e7
    assert a > 0 and tide.predicted_range(times, values, cutoff + 14 * tide.DAY, 14) == a
    assert tide.measured({i * tide.HOUR: 1 for i in range(23)}, 0) is None

    rows = [
        dict(day=date(year, 8, k), anglers=20, chinook=k, named=True)
        for year in (2014, 2015, 2020)
        for k in range(1, 22)
    ]
    predictions = {(r["day"], 1): 1 + r["day"].day % 7 for r in rows}
    before, slope = tide.residuals(rows, "chinook", predictions, 1)
    assert slope is not None
    rows[-1]["chinook"] = 90
    after, new_slope = tide.residuals(rows, "chinook", predictions, 1)
    assert slope == new_slope
    assert before[:-1] == after[:-1] and before[-1] != after[-1]
    assert rates.stats(before)["tide"]["weighted"] >= 0
    assert tide.residuals(rows[:8], "chinook", predictions, 1) == ([], None)
