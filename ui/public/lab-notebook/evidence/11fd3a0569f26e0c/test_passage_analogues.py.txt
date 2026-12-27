"""Historical salmon counts at two sites. No live fetches or protected years."""
import json
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/passage_analogues_20261227"


@pytest.fixture
def replay(monkeypatch):
    for folder in ("bonneville_20261227", "ballard_passage_20261227", HERE.name):
        monkeypatch.syspath_prepend(str(HERE.parent / folder))
    import analogues
    return analogues


def test_full_window_same_dates_and_sealed_cutoffs(replay):
    rows = [[1]*31 for _ in range(8)]
    for lag in replay.DELAY:
        prefix = [1]*(14-lag)
        assert replay.projection(rows, prefix, 13, lag, 3) == [1]*14
        for bad in [prefix[:-1], prefix+[1000]]:
            with pytest.raises(AssertionError):
                replay.projection(rows, bad, 13, lag, 3)
    with pytest.raises(AssertionError):
        replay.projection(rows[:-1], [1]*7, 13, 7, 3)
    with pytest.raises(AssertionError):
        replay.projection(rows, [1]*9, 13, 5, 3)
    with pytest.raises(AssertionError):
        replay.projection(rows, [1]*12, 18, 7, 3)


def test_similarity_uses_shape_and_matches_previous_control(replay):
    assert replay.similarity([1]*7, [1]*7) == 1
    assert replay.similarity([1]*7, [3]*7) == .5
    assert replay.similarity([1]*7, [0, 0, 0, 1, 2, 2, 2]) < 1
    curves = replay.bon.curves_from_mean([1]*31, list(range(31)))
    known = [55]*11
    methods = replay.dam_controls(curves, known, 13, 3)
    assert methods == replay.bon.predict(curves, known, 13)
    for lag in (3, 7):
        prediction = replay.dam_controls(curves, known[:14-lag], 13, lag)
        assert prediction["held"] == [55]*14
        assert prediction["calendar"] == list(range(13, 27))


def test_overlapping_starts_and_year_weights(replay):
    def row(x):
        return {k: [x]*14 for k in (*replay.FLOW, "season")}
    records = {2017: {13: row(-1), 14: row(-1)}, 2019: {13: row(4)}}
    block = replay.summary(records, range(14), False, total=True)
    assert block["dates"] == 29
    assert block["n"] == 3
    assert block["scores"]["similar"]["score"] == 35
    assert block["scores"]["held"]["pooled"]["mae"] == 28
    daily = replay.summary(records, range(14), True)
    assert daily["n"] == 42
    assert daily["scores"]["smooth"]["score"] == pytest.approx(6**.5)


def test_saved_summaries_match_original_delays_and_rules(replay):
    data = json.loads((HERE / "results.json").read_bytes())
    for group, by_lag in data.items():
        assert set(by_lag) == {"3", "7"}
        for lag, entry in by_lag.items():
            assert len(entry["daily"]) == 14
            assert entry["lag"] == int(lag)
            assert max(entry["years"]) <= 2025
            assert entry["decision"] == replay.decision(entry, group == "ballard")
            assert entry["decision"]["passed"] == (group == "april_may_earlier")
            if group == "ballard":
                assert replay.locks.rounded(replay.evaluate(replay.lock_inputs(), int(lag), True)) == entry
