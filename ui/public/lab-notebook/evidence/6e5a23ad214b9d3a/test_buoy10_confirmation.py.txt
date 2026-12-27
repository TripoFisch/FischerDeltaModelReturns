"""Season and geographic confirmation use only archived accounting in CI."""

from datetime import date
import importlib.util
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/buoy10_confirmation_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    spec = importlib.util.spec_from_file_location("buoy10_confirmation", HERE / "verify.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_saved_retention_verdict_and_common_dates():
    archive = json.loads((HERE / "results.json").read_bytes())
    assert not archive["oregon_pass"]
    assert set(archive["years"]) == {"2023", "2024", "2025", "2026"}
    for year, section in archive["years"].items():
        water = section["water"]
        assert len(water["leads"]) == 14 and min(r["n"] for r in water["leads"]) >= 17
        assert sum(r["tide"]["rmse"] < r["held"]["rmse"] for r in water["leads"]) == water["wins"] >= 10
        assert water["passed"]
        for state in ["washington", "oregon"] if year == "2026" else ["oregon"]:
            result = section[state]
            assert result["dates"] + result["source"]["omitted"] == 21
            assert len(result["bands"]) == 4 and len(result["leads"]) == 14
            for row in result["bands"]:
                width = row["days"][1] - row["days"][0] + 1
                assert row["dates"] == result["dates"] == row["n"] // width
                assert row["weighted_effort"] == width * result["effort"]
            for group, field, cutoff in [("leads", "lead_guard", 1.05), ("bands", "band_gain", 0.95)]:
                assert result[field] == all(
                    row["tide"]["rmse"] <= cutoff * min(row[k]["rmse"] for k in ("flat", "week"))
                    for row in result[group]
                )
            assert result["support"] and result["lead_guard"]
            assert result["passed"] == result["band_gain"] == (year == "2024")
            outcome = "both_error_checks" if result["passed"] else "miss"
            assert result["omit_each_date"] == {outcome: result["dates"]}
    wa = archive["years"]["2026"]["washington"]
    assert wa["effort"] == 2901 and wa["source"]["kind"] == "reported anglers"
    assert archive["years"]["2024"]["oregon"]["source"]["kind"] == "sampled anglers"
    assert wa["bands"][-1]["tide"]["bias"] == pytest.approx(-14.93565, abs=0.00001)


def test_new_prediction_reproduces_prior_rule_without_effort_or_catch_inputs(study):
    training = [
        dict(day=date(y, 8, i), anglers=15 + i, chinook=2 + i % 4, named=False)
        for y in (2014, 2018)
        for i in range(1, 22)
    ]
    future = dict(day=date(2024, 8, 9), anglers=10, chinook=11, named=True)
    forecasts = {(r["day"], 1): 1 + 0.1 * (r["day"].day % 4) for r in training + [future]}
    old, slope = study.tide.residuals(training + [future], "chinook", forecasts, 1)
    centers = []
    for week in range(3):
        subset = [r for r in training if study.rates.week(r) == week]
        centers.append(
            sum(r["anglers"] * forecasts[r["day"], 1] for r in subset) / sum(r["anglers"] for r in subset)
        )
    params = dict(
        slope=slope,
        centers=centers,
        flat=100 * study.rates.fit(training, "chinook")[0],
        weekly=[100 * x for x in study.rates.fit(training, "chinook", True)],
    )
    guess = study.predict(future["day"], forecasts[future["day"], 1], params)
    for k in guess:
        assert guess[k] - 110 == pytest.approx(old[0][-1][k])
    future.update(anglers=10000, chinook=0)
    assert study.tide.residuals(training + [future], "chinook", forecasts, 1)[1] == slope
    assert study.predict(date(2026, 8, 9), forecasts[future["day"], 1], params) == guess


def test_support_applies_to_each_week_lead_and_water_driver(study):
    rows = [dict(day=date(2026, 8, i), anglers=50, kept=2) for i in range(1, 22)]
    params = {k: dict(slope=4, centers=[1] * 3, flat=0, weekly=[0] * 3) for k in range(1, 15)}
    forecasts = {(r["day"], k): 2 for r in rows for k in params}
    assert study.evaluate(rows, {}, forecasts, params, dict(passed=True))["passed"]
    assert not study.evaluate(rows, {}, forecasts, params, dict(passed=False))["passed"]
    for r in rows[:5]:
        del forecasts[r["day"], 14]
    trial = study.evaluate(rows, {}, forecasts, params, dict(passed=True))
    assert trial["leads"][-1]["n"] == 16
    assert not trial["passed"] and not trial["support"]
