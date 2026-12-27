"""Check the Little Falls clock cutoffs, cancellation and paired replays offline."""
from math import exp
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/pompton_flow_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import route
    import components
    import correction

    return route, components, correction


def test_anchor_excludes_later_revisions(study):
    route, _, _ = study
    h = route.H
    records = {6*h: (12, 12*h+1), 5*h: (11, 12*h), 7*h: (30, 10*h)}
    assert route.anchor(records, 12*h, 6) == dict(time=5*h, held=11, modified=12*h)
    assert route.anchor(records, 12*h, 2)["held"] == 30
    assert route.anchor(records, 20*h, 2) is None


def test_shortest_supported_curve_and_first_departure(study):
    route, _, _ = study
    h = route.H
    ref = dict(issued=11*h, reason="short")
    curve = [[i*h, 1.0] for i in range(12, 67, 6)]
    source = [dict(issued=11*h, kcfs=curve)]
    assert route.prior(source, ref, 24*h) == curve
    assert route.prior(source, ref, 24*h + 1) is None
    assert route.transfer((curve, curve), 18*h, 12) is None
    assert route.transfer((curve, curve), 18*h, 6) == (route.KCFS, route.KCFS)


def test_diagnostics_do_not_add_cancelled_errors(study):
    _, components, _ = study
    row = components.split(10, 7, 12, 6, 15, 17)
    assert row == dict(pine=-2, pompton=1, balance=3, total=2)
    result = components.account([dict(row, target=100)], False)
    assert result["pine"]["share"] == -1
    assert result["balance"]["share"] == 1.5
    with pytest.raises(AssertionError):
        components.split(10, 7, 12, 6, 15, 16)


def test_decay_uses_total_age_and_is_nonnegative(study):
    route, _, fade = study
    assert fade.correction(10, 4, 12*route.H) == pytest.approx(10 + 4*exp(-1))
    assert fade.correction(1, -10, 12*route.H) == 0


def test_replay_all_clocks(study):
    route, components, fade = study
    cases = route.calculate()
    assert cases == route.read(HERE / "comparison.json")
    assert len(cases["autumn-6-6"]["pairs"]) == 420
    assert len(cases["december-6-snapshot"]["pairs"]) == 49
    assert not any(r[m]["decision"]["passed"] for r in cases.values() for m in ("sum", "change"))
    report = components.report()
    assert report == route.read(HERE / "budget.json")
    assert report["qualified"] and report["priority"] is None
    result = fade.calculate()
    assert result == route.read(HERE / "correction.json")
    assert result["spring-2"]["half"] == [0, 0]
    assert result["summer-6"]["half"] == [0, 23]
    assert not any(r["decision"]["passed"] for r in result.values())
