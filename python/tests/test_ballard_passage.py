"""Check provenance, exclusion of later data, daily forecasts and failed years."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2]/"tools/validation/ballard_passage_20261227"


@pytest.fixture
def trial(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import lock_history
    import lock_passage

    return lock_history, lock_passage


def test_only_historical_offsets_and_explicit_zero(trial):
    src, _ = trial
    raw = '{"sockeye":{"data":[{"count_datetime":"2026-06-14","count_current":999,'
    sample = raw+'"count_1year":0,"count_2year":null,"count_12year":8}]}}'
    records = src.records(sample)
    assert "2026" not in records
    assert records["2025"] == {"06-14": 0} and records["2024"] == {}
    assert records["2014"] == {"06-14": 8}
    with pytest.raises(AssertionError):
        src.records(sample.replace('"count_1year":0', '"count_1year":-1'))
    with pytest.raises(AssertionError):
        src.records(sample.replace('"count_1year":0', '"count_1year":0,"count_1year":1'))


def test_annual_support_and_incomplete_seasons(trial):
    src, _ = trial
    study = src.read(HERE/"counts.json")
    totals = {y: v["annual"] for y, v in study["years"].items()}
    quality = src.reconcile(totals, study["observations"])
    assert quality["years"] == study["years"] and not quality["passed"]
    assert quality["support"] == [9, 0]
    assert len(quality["years"]["2022"]["missing"]) == 9
    assert quality["years"]["2016"]["difference"] == -37046
    assert quality["years"]["2024"]["all_dates_match"] and not quality["years"]["2024"]["eligible"]


def test_no_target_counts_or_current_year_in_training(trial):
    _, calc = trial
    base = [2.]*50
    history = dict.fromkeys(calc.DATES[:7], 11)
    first = calc.predict(history, base, "06-25", 7)
    assert first["cutoff"] == "06-18" and first["scale"] == 4
    assert first["predictions"][0]["recent"] == 8
    assert first["predictions"][-1]["date"] == "07-08"
    with pytest.raises(AssertionError):
        calc.predict({**history, "06-19": 0}, base, "06-25", 7)
    with pytest.raises(AssertionError):
        calc.calendar(dict.fromkeys((*calc.TRAIN, 2017)))
    assert calc.crossing([1]*50, 50) == 24


def test_reproduce_and_retain_adverse_year(trial):
    src, calc = trial
    study = src.read(HERE/"counts.json")
    result = calc.calculate(study)
    assert result == src.read(HERE/"passage.json")
    assert not result["passed"] and not result["timing"]["passed"]
    assert result["delays"]["3"]["failures"] == ["2017 week two vs calendar"]
    assert result["delays"]["7"]["passed"]
    for result in result["delays"].values():
        assert len(result["runs"]) == 16 and result["overall"]["dates"] == 140
        assert result["bands"]["8-14"]["n"] == 112
