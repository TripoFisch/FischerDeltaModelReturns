"""Check the thermometer overlap and day-ahead observation boundaries in New York."""
from datetime import date
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/harbor_heat_20261227"


@pytest.fixture
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import thermometers
    import local_decay

    return thermometers, local_decay


def test_only_common_hours_count(local):
    src, _ = local
    assert src.paired([None]*3+[1]*21, [2]*21+[None]*3) is None
    assert src.paired([None]*2+[1]*22, [2]*22+[None]*2) == [20, 1, 2]


def test_season_and_cutoff(local):
    _, study = local
    d = date(2024, 2, 29)
    assert study.calendar_day(d) == study.calendar_day(date(2019, 2, 28))
    with pytest.raises(AssertionError):
        study.regular({d: 5})
    cutoff = d.toordinal() * 24 + 21
    observations = {cutoff - i: 15.0 for i in range(72)}
    normal = {t // 24: 13 for t in observations}
    state = study.recent(observations, normal, d, 2)
    assert state == (15, cutoff, 2)
    assert state == study.recent(observations | {cutoff+1: 1000}, normal, d, 2)
    assert study.recent(observations, normal, d, 6) == (15, cutoff-4, 2)
    assert study.recent({t: v for t, v in observations.items() if t <= cutoff-3}, normal, d, 2) is None


def test_daily_scores_and_station_limits(local):
    src, study = local
    d = src.calculate(src.read(HERE / "stations.json"))
    assert d == src.read(HERE / "support.json")
    assert all(g["supported"] for g in d["sites"].values())
    assert not any(g["interchangeable"] for g in d["pairs"].values())
    out = study.calculate()
    assert out == src.read(HERE / "decay.json")
    for case in out.values():
        assert case["scores"]["14"]["n"] * 7 == case["scores"]["8-14"]["n"]
        assert not any(x["passed"] for x in case["decisions"].values())
