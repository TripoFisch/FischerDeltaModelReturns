"""Weather, clock, geography and habitat gates for the archived Columbia tests."""

import math
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/longview_weather_20261227"


@pytest.fixture
def lab(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import air_archive as grab
    import weather_inputs as inputs
    import longview_air as air
    import daily_habitat as habitat
    import airport_check as airport

    return grab, inputs, air, habitat, airport


def test_message_bounds_and_member(lab):
    g, i, *_ = lab
    t = next(g.cycles()) - 15 * g.H
    idx = b"1:0:d=2026022812:TMP:2 m above ground:6 hour fcst:ENS=low-res ctl\n2:46:d=2026022812:RH:other"
    assert g.bounds(idx, t, 6) == (0, 46)
    for bad in (
        idx.replace(b"low-res ctl", b"perturbation 1"),
        idx.replace(b"6 hour", b"12 hour"),
        idx.replace(b"46:", b"0:"),
    ):
        with pytest.raises(ValueError):
            g.bounds(bad, t, 6)
    tags = dict(
        GRIB_ELEMENT="TMP",
        GRIB_SHORT_NAME="2-HTGL",
        GRIB_UNIT="[C]",
        GRIB_PDS_PDTN="1",
        GRIB_REF_TIME=str(t),
        GRIB_FORECAST_SECONDS="21600",
        GRIB_VALID_TIME=str(t + 21600),
        GRIB_PDS_TEMPLATE_ASSEMBLED_VALUES="0 0 4 0 107 0 0 1 6 103 0 2 255 0 0 1 0 30",
        GRIB_IDS="CENTER=7(US-NCEP) TYPE=3(Control_forecast)",
    )
    i.check_grib(tags, t, 6)
    for bad in (
        dict(GRIB_UNIT="[K]"),
        dict(GRIB_VALID_TIME=str(t)),
        dict(GRIB_IDS="CENTER=7(NCEP) TYPE=4(x)"),
    ):
        with pytest.raises(AssertionError):
            i.check_grib(tags | bad, t, 6)


def test_grid_direction_and_timing(lab):
    _, i, a, _, _ = lab
    assert i.sample_grid([[1, 2], [3, 4]], 46.5, -123) == 1
    assert i.sample_grid([[1, 2], [3, 4]], 46, -122.5) == 4
    assert i.sample_grid([[1, 2], [3, 4]], 46.25, -122.75) == 2.5
    h = i.H
    assert a.anomaly(3 * h, {0: 4, 6 * h: 10}, {"12-31": 6, "01-01": 0}) == 1
    # The air normal changes at midnight standard time, 08 UTC.
    assert a.anomaly(8 * h, {6 * h: 10, 12 * h: 10}, {"12-31": 6, "01-01": 0}) == 10


def test_unavailable_inputs_fail_closed(lab):
    _, i, a, _, _ = lab
    src = i.read(HERE / "inputs.json")
    run = src["runs"][0]
    normal = i.read(HERE / "normals.json")["celsius"]
    obs = src["months"]["3"]
    c = run["origin"]
    prior = {t: v for t, v in obs["hourly"] if t <= c - 2 * i.H}
    scenario = [prior, obs["calendar"], normal, 2]
    with pytest.raises(AssertionError):
        a.forecast(run, prior | {c: 30}, *scenario[1:])
    with pytest.raises(AssertionError):
        a.forecast(run | dict(gefs=run["gefs"] | dict(ready=c + 1)), *scenario)
    assert not a.forecast(run | dict(gefs=run["gefs"] | dict(complete=False)), *scenario)[1]
    field = run["gefs"] | dict(series=[[t, 0.0] for t, _ in run["gefs"]["series"]])
    _, result = a.forecast(run | dict(gefs=field), prior, obs["calendar"], dict.fromkeys(normal, 0.0), 2)
    assert len(result) == 336 and all(p["memory"] == p["weather"] for p in result.values())


def test_exact_constant_forcing(lab):
    _, i, a, _, _ = lab
    clock = {j * i.H: 0 for j in range(1, 25)}
    air = {j * i.H: 3 for j in range(0, 25, 6)}
    r = a.heat(0, clock, air, {"12-31": 1, "01-01": 1})
    expected = 2 * a.K * a.TAU / (a.DEPTH * a.CAPACITY) * (1 - math.exp(-1 / 14))
    assert r[24 * i.H] == pytest.approx(expected)


def test_actual_minute_and_unique_match(lab):
    _, i, _, _, airport = lab
    c = next(i.cycles())
    t = c + i.H
    field = dict(complete=True, issue=c - 15 * i.H, ready=c, series=[[c - 3 * i.H, 8], [c + 3 * i.H, 14]])
    obs = {c - 1: 12, t - 60: 9, t + 60: 11, t + 2 * i.H + 901: 10}
    rows = list(airport.match(c, field, obs, {"02-28": 10}))
    assert len(rows) == 1 and rows[0][1] == t - 60 and rows[0][2] == pytest.approx(2 - 1 / 60)
    assert rows[0][3] == -1


def test_utc_dates_and_partial_days(lab):
    _, i, a, h, _ = lab
    c = next(i.cycles())
    days = dict(h.dates(c))
    assert list(days) == list(range(1, 14)) and days[1][0] == c + 21 * i.H
    assert days[13][-1] == c + 332 * i.H
    preds = {t: dict.fromkeys(a.METHODS, 19) for t in days[1]}
    obs = dict.fromkeys(days[1][4:], 18)
    profile = dict(cycle=c, unavailable=True)
    assert len(list(h.daily(c, preds, obs, profile))) == 1
    assert not list(h.daily(c, dict(list(preds.items())[1:]), obs, profile))
    obs.pop(days[1][-1])
    assert not list(h.daily(c, preds, obs, profile))


def test_saved_weather_comparison(lab):
    _, i, a, h, _ = lab
    original = i.read(HERE / "scores.json")
    replay = a.calculate(i.read(HERE / "inputs.json"), i.read(HERE / "normals.json"))
    assert not replay["advance"]
    for label, r in replay["results"].items():
        assert r["failures"] == original["results"][label]["failures"]
        assert r["full"]["14"]["n"] == 72
        assert r["full"]["8-14"]["weather"]["rmse"] > r["full"]["8-14"]["memory"]["rmse"]
        assert r["official"]["1-3"]["weather"]["rmse"] < r["official"]["1-3"]["profile_minimum_rms"]
    assert sum(r["official"]["1-3"]["n"] for k, r in replay["results"].items() if k.endswith("-2")) == 825
    daily = h.calculate()
    assert not daily["advance"]
    for label, record in daily["groups"].items():
        assert len(record["starts"]) == 3 and sum(r["dates"] for r in record["starts"]) == 39
        assert record["common"]["n"] == (0 if label.startswith("2023") else 6)
        assert all(not r["sufficient"] for r in record["windows"].values())
    assert not i.read(HERE / "airport.json")["study_adjustment"]
