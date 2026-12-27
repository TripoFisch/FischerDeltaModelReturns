"""Check timing, matched samples, model fields and the frozen research forecast."""

from datetime import date
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/harbor_forecast_20261227"


@pytest.fixture
def experiments(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import harbor_tendency
    import harbor_morning
    import battery_outlook
    import nyofs_headers

    return harbor_tendency, harbor_morning, battery_outlook, nyofs_headers


def test_tendency_cannot_see_later_hours(experiments):
    study, _, _, _ = experiments
    d = date(2024, 3, 1)
    t = d.toordinal() * 24 + 21
    normal = {i // 24: 10. for i in range(t - 72, t + 4)}
    hours = {t - i: 10. if i >= 6 else 12. for i in range(72)}
    state = study.prior.recent(hours, normal, d, 2)
    recent = study.features(hours, normal, d, 2, state)
    assert recent == pytest.approx((0.5 - 1 / 6, 1.5))
    hours[t + 1] = -100
    assert study.features(hours, normal, d, 2, state) == recent
    for i in range(3, 6):
        del hours[t - i]
    assert study.features(hours, normal, d, 2, study.prior.recent(hours, normal, d, 2))[1] == 0.
    for sign in (-1, 1):
        assert study.adjusted(1, 10., (10, 10), {"1": {"weights": [sign, sign]}}) == 10 + sign * 2
    assert study.adjusted(4, 10., (10, 10), {}) == 10.


def test_replay_and_gates(experiments):
    study, morning, _, _ = experiments
    late = study.run()
    early = morning.run()
    assert late == study.read(HERE / "tendency.json")
    assert early == study.read(HERE / "morning.json")
    assert {k for k, v in late.items() if v["decision"]["passed"]} == set(early)
    assert early["8531680-6"]["decision"]["failures"] == ["early ratings vs held"]
    assert all(early["8518750-" + h]["decision"]["passed"] for h in ("2", "6"))
    for g in [*early.values(), *late.values()]:
        assert all(max(model["years"]) <= 2019 for season in g["fit"].values() for model in season.values())
        assert all(g["scores"][str(d)]["trial"] == g["scores"][str(d)]["fitted"] for d in range(4, 15))


def test_forecast_and_time_bounds(experiments):
    _, _, src, _ = experiments
    saved = src.read(src.OUTLOOK)
    assert src.check()["sha256_lf"] == "d609e30b5f995672bb8968b42199d02dfb688370c63fecadf745ecdd3f53e354"
    with pytest.raises(AssertionError):
        src.forecast(saved["received"] - 1)
    with pytest.raises(AssertionError):
        src.forecast(src.STOP)
    assert saved["received"] <= saved["prepared"] < src.STOP
    for lag, s in saved["delays"].items():
        assert src.instant(s["latest"]) <= src.T - int(lag) * src.H
        assert s["hours"] == 72 and s["rows"][0]["date"] == "2026-12-28"
        assert s["rows"][-1]["date"] == "2027-01-10"
        assert len(s["rows"]) == 14


def test_nyofs_headers_are_not_temperature(experiments):
    _, _, _, src = experiments
    record = src.read(HERE / "nyofs.json")
    src.check(record)
    assert len(record["catalogue"]) == 4
    next(iter(record["headers"].values()))["fields"]["temp"] = "Water Temperature"
    with pytest.raises(AssertionError):
        src.check(record)
