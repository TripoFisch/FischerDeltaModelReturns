"""Check the calendar scaling, count cutoffs and stored biological verdict."""

from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/bonneville_returns_20261227"


@pytest.fixture
def passage_model(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import passage_returns

    return passage_returns


def test_prior_passage_only(passage_model):
    model = passage_model
    assert set(model.preseason()) == set(range(2018, 2026))
    base = {"calendar": [100.]*107, "smooth": [100.]*107}
    plans = {y: 20000 for y in range(2018, 2023)}
    actual = {y: 10700 for y in range(2018, 2022)}
    profile, info = model.scaled(base, plans, actual, 2022)
    assert info["factor"] == 1 and profile == base
    plans[2022] *= 2
    profile, info = model.scaled(base, plans, actual, 2022)
    assert sum(profile["smooth"]) == pytest.approx(21400)
    with pytest.raises(AssertionError):
        model.scaled(base, plans, {**actual, 2022: 123}, 2022)


@pytest.mark.parametrize("delay", [3, 7])
def test_daily_count_cutoff(passage_model, delay):
    base = {"calendar": [100.]*107, "smooth": [100.]*107}
    history = [80.]*(13-delay+1)
    result = passage_model.project(base, base, history, 13, delay)
    assert result["recent"] == result["combined"]
    assert result["held"] == [80.]*14
    with pytest.raises(AssertionError):
        passage_model.project(base, base, history+[3000], 13, delay)


def test_paired_population_and_delays(passage_model):
    model = passage_model
    record = model.read(HERE/"passage.json")
    assert not record["passed"]
    for lag in ("3", "7"):
        row = record["delays"][lag]
        assert row["decision"] == model.judge(row)
        assert row["decision"]["week_improved"] == ["2024"]
        assert row["years"] == list(range(2022, 2026))
        assert row["starts"] == 324 and row["total"]["dates"] == 376
        assert row["bands"]["8-14"]["n"] == 324*7
        assert all(row["days"][str(i)]["n"] == 324 for i in range(1, 15))
        for entry in row["scaling"]:
            assert entry["training"] == list(range(entry["year"]-4, entry["year"]))
