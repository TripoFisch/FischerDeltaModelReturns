"""Verify the Morgan City archive, thermal response and unscored winter outlook offline."""
from math import exp
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/morgan_heat_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import morgan_exchange
    import morgan_memory
    import morgan_start
    import morgan_water
    import preserve

    return morgan_water, morgan_memory, morgan_exchange, morgan_start, preserve


def test_time_and_version_cutoff(study):
    src, mem, *_ = study
    t = src.TRIAL
    raw = {t-i*src.H: (7., t) for i in range(76)}
    raw[t-2*src.H] = (8., t+1)
    gate = src.prior(raw, t, 2)
    assert gate["available"] == 71 and gate["latest"] == t-3*src.H
    for i in (3, 4):
        raw[t-i*src.H] = (20., t+1)
    assert not src.prior(raw, t, 2)["ok"]
    assert src.prior(raw, t, 6)["ok"]
    values = {s: v for s, (v, m) in raw.items() if m <= t}
    values[t] = -1.
    assert mem.history(values, t, 6, dict.fromkeys(range(365), 7.))["anomaly"] == 0
    assert not mem.daily({t+i*src.H: 12. for i in range(19)})


def test_missing_winter_and_false_matches(study):
    src, _, exchange, *_ = study
    support = src.support(src.read(HERE / "temperatures.json"))
    assert support == src.read(HERE / "support.json")
    assert not support["qualified"] and support["quarters"] == [0, 8, 9, 8]
    assert src.read(HERE / "agencies.json")["nearest"]["metres"] > 1000
    air = src.read(HERE / "air.json")
    assert air["qualified"] and len(air["runs"]) == 25
    for run in air["runs"]:
        assert len(exchange.valid(run)) == 58
    run["ready"] = run["start"]+1
    with pytest.raises(AssertionError):
        exchange.valid(run)


def test_analytic_response_and_constrained_fit(study):
    _, mem, hx, adj, _ = study
    assert hx.BANDS == mem.BANDS
    assert hx.section([-2, 2], [5, 9]) == dict(width=7, area=12, depth=12/7)
    assert hx.relax(10, 2, .5) == pytest.approx((2+16*(1-exp(-.5)), 2+8*exp(-.5)))
    assert hx.relax(9, 9, .001) == (9, 9)
    assert adj.weights([(2, 0, 1), (0, 1, .25)]) == pytest.approx((.5, .25))
    assert adj.weights([(2, 0, -1), (0, 1, 1.25)]) == (0, 1)
    assert adj.weights([(1, 1, .5), (1, 1, .5)]) == (0, .5)
    assert [mem.thermal(x) for x in (11.9, 12, 27.9, 28)] == [0, 1, 1, 2]


def test_replay_and_failed_seasonal_test(study):
    src, _, _, adj, _ = study
    result = adj.calculate()
    assert result == src.read(HERE / "initial.json")
    for group in result["delays"].values():
        metrics = group["scores"]
        assert metrics["overall"]["distinct_dates"] == 238
        assert len(group["rows"]) == 350
        assert all(set(g["predictions"]) == set(adj.METHODS) | {"season", "fitted"} for g in group["rows"])
        assert metrics["bands"]["8-14"]["start_weather"]["width"] < metrics["bands"]["8-14"]["held"]["width"]
        assert group["decision"]["failures"] == ["quarter 3 4-7 vs holding", "quarter 3 8-14 vs holding"]
        assert not group["decision"]["passed"]


def test_preserved_outlook_has_no_answers(study):
    src, _, _, _, p = study
    assert p.check()["sha256_lf"] == "f87e0baa514d48a2bb31b051d92f5a977f05cea1d76429e87ac4130c3e12a4b3"
    output = src.read(p.OUTLOOK)
    with pytest.raises(AssertionError):
        p.forecast(p.START)
    for lag, group in output["delays"].items():
        assert group["history"]["last"] == p.INPUT-int(lag)*p.H
        assert [row["target"] for row in group["rows"]] == list(range(p.START, p.LAST, p.DAY))
        for row in group["rows"]:
            assert "observed" not in row and len(row["predictions"]) == 7
            assert row["hours_to_noon"] == pytest.approx((row["target"]+p.DAY/2-output["prepared"])/p.H)
