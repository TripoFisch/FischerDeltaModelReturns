"""Check availability, date grouping, calibration and disclosure for the Hudson study."""
from datetime import date
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/hudson_bass_heat_20261227"


@pytest.fixture
def trial(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import harbor_signal
    import regional_trip

    return harbor_signal, regional_trip


def test_cutoff_and_missing_thermometers(trial):
    src, _ = trial
    day = date(2025, 4, 1)
    end = 24*day.toordinal() + 2
    series = {k: 10 for k in range(end-19, end+1)}
    series[end+1] = 28
    assert src.window(day, 2, series) == 10
    assert src.window(day, 6, series) is None
    a, b, c = src.SITES
    assert src.combine({a: 1}) == (None, (a,), False)
    assert src.combine({a: 1, b: .6}) == (.8, (a, b), True)
    assert src.combine({a: 1, b: 1, c: 1}) == (1., (a, b, c), False)


def test_all_origins_share_one_sample(trial):
    src, _ = trial
    d = date(2024, 3, 5)
    groups = {d: (4, 1)}
    complete = {(d-(l-1)*src.DAY, lag): (1, src.SITES, False) for lag, l in src.KEYS}
    result = src.eligible_days(groups, complete)
    assert len(result[d][2]) == 28
    assert not src.support(groups, result, "later")["qualified"]
    complete[d-13*src.DAY, 6] = (None, (), False)
    assert not src.eligible_days(groups, complete)


def test_no_future_fit_or_weighting_by_duplicate_leads(trial):
    _, study = trial
    assert study.scale([(2, .25), (2, 1)], 3) == pytest.approx(2)
    with pytest.raises(AssertionError):
        study.fit({date(2021, 4, 1): (2, 1, {})}, (2, 1), [1]*12)
    pred = dict.fromkeys(study.METHODS, .25)
    report = study.score([(date(2022, 4, 1), 3, 3, pred), (date(2022, 4, 2), 1, 0, pred)]*2)
    assert report["observed"] == 3 and report["leads"] == 2
    assert report["calendar"]["expected"] == 1
    assert report["calendar"]["brier"] == pytest.approx(.4375)
    assert report["calendar"]["day_brier"] == pytest.approx(.3125)
    assert study.evaluate(dict(qualified=False), {}) == {"unscored": True}


def test_complete_aggregate_evidence(trial):
    src, study = trial
    cover = src.read(HERE / "coverage.json")
    assert cover["hashes"] == src.source_hashes()
    assert cover["periods"]["later"]["dates"] == 186
    scores = src.read(HERE / "scores.json")
    study.check(scores, cover)
    assert scores["delays"]["6"]["overall"]["all"]["observed"] == 428
    assert all(not v["decision"]["passed"] for v in scores["delays"].values())
    for path in HERE.glob("*.json"):
        assert all(x not in path.read_bytes() for x in (b"ID_CODE", b"LEADER", b"INTSITE"))
