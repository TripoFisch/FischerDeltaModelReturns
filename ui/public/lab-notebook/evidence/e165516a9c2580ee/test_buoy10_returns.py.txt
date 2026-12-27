"""Offline checks for dated forecast inputs and paired fishery reports."""
from copy import deepcopy
from datetime import date
import json
from math import sqrt
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/buoy10_returns_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import return_sources
    import return_rates
    import paired_reports

    return return_sources, return_rates, paired_reports


def test_plans_are_complete_and_early_only_for_shorter_series(study):
    source, rates, _ = study
    data = source.read(HERE / "support.json")
    source.verify(data)
    assert not data["passed"] and len(data["early_plans"]) == 9
    assert data["council"]["2023"]["amended_late"]
    assert data["council"]["2016"]["chapter_II_differences"] == {"SCH": 89500}
    assert len(data["sources"]) == 44
    plan = data["early_plans"]["2025"]
    assert rates.run_input(plan, 2025) == 718000
    with pytest.raises(AssertionError):
        rates.run_input(plan, 2024)
    with pytest.raises(AssertionError):
        rates.run_input(plan | dict(created="20250701"), 2025)
    with pytest.raises(AssertionError):
        rates.run_input(plan | dict(reported=data["spring_updates"]["2025"]["forecast"]), 2025)
    doubled = deepcopy(data)
    doubled["early_plans"]["2025"]["groups"]["SRW"] = 9000
    with pytest.raises(AssertionError):
        source.verify(doubled)


def test_fit_uses_only_training_dates_and_no_future_effort(study):
    _, rates, _ = study
    reports = [dict(day=date(y, 8, d), kept=2, anglers=10) for y in rates.CAL for d in range(1, 22)]
    known = dict(flat=10., week=10., tide=10.)
    control = {(r["day"], k): known for r in reports for k in rates.LEADS}
    runs = dict.fromkeys(rates.CAL, 400000)
    params = rates.fit(reports, control, runs)["1"]
    assert params["rescaled"] == pytest.approx(2.)
    assert params["salmon"] == pytest.approx(2./400000)
    pred = rates.predict(known, 600000, params)
    assert pred["salmon"] == pytest.approx(30)
    assert pred["rescaled"] == pytest.approx(20)
    future = date(2023, 8, 1)
    with pytest.raises(AssertionError):
        rates.fit(reports, control | {(future, 1): known}, runs)
    with pytest.raises(AssertionError):
        rates.fit(reports + [dict(day=future, kept=2000, anglers=1)], control, runs)
    with pytest.raises(AssertionError):
        rates.fit(reports, control, runs | {2024: 900000})


def test_daily_errors_rebuild_all_annual_and_grouped_scores(study):
    _, rates, _ = study
    output = rates.read(HERE / "rates.json")
    assert output["training_dates"] == 83
    combined = output["combined_WA"]
    assert combined["dates"] == 75 and combined["effort"] == 10163
    for daily, aggregate in combined["daily"].items():
        for method, score in aggregate.items():
            full = sum(v["effort"]*v["daily"][daily][method]["rmse"]**2 for v in output["WA"].values())
            assert sqrt(full/combined["effort"]) == pytest.approx(score["rmse"])
    for row in [combined, *output["WA"].values(), *output["OR"].values()]:
        for first, last in rates.BANDS:
            for key, block in row["bands"][f"{first}-{last}"].items():
                values = [row["daily"][str(i)][key]["rmse"]**2 for i in range(first, last+1)]
                assert sqrt(sum(values)/len(values)) == pytest.approx(block["rmse"])
                assert block["p10"] <= block["p90"]
    decision = rates.decision(output["WA"], combined, output["OR"])
    assert output["decision"] == decision and decision["transfer_pass"]
    assert not decision["washington_pass"] and "2024 vs tide" in decision["washington_failures"]


def test_reports_cannot_conflate_units_or_pair_different_dates(study):
    _, _, matched = study
    d = json.loads((HERE / "paired.json").read_bytes())
    assert matched.check(d["reports"]) == d["decision"] == {"passed": True, "failed": []}
    for y, pair in d["reports"].items():
        assert (y == "2024") == ("difference" in pair)
        assert pair["WA"]["common"]["dates"] == pair["OR"]["common"]["dates"]
        assert len(pair["WA"]["daily"]) == len(pair["OR"]["daily"]) == 14
    comparison = d["reports"]["2024"]
    diff = comparison["difference"]
    assert diff["positive"] == 12
    assert diff["mean"] == pytest.approx(comparison["OR"]["common"]["equal"] -
                                         comparison["WA"]["common"]["equal"])
    comparison["WA"]["weeks"]["3"]["dates"] = 2
    assert not matched.check(d["reports"])["passed"]
    with pytest.raises(AssertionError):
        matched.difference({}, {}, [date(2024, 8, 1)], "estimated trips")
    with pytest.raises(AssertionError):
        matched.difference({}, {}, [date(2023, 8, 1)], "sampled anglers")
