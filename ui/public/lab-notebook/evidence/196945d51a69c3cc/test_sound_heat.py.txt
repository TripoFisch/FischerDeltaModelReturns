"""Puget Sound thermal and geographic audit checks using archived files only."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2]/"tools/validation/sound_heat_20261227"


@pytest.fixture
def station(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import tacoma_heat as heat

    return heat


def test_sensor_and_station_identity(station):
    audit = station.read(HERE/"inventory.json")
    gauges = audit["gauges"]
    assert set(k for k, v in gauges.items() if v["advance"]) == {"9446484"}
    assert gauges["9446484"]["immersion_m"] == pytest.approx(3.465)
    assert not gauges["9446807"]["listed"]
    assert all(x["matches"]["9446484"]["code"] == "tccb" for x in audit["forecasts"].values())
    assert [x["hours"] for x in audit["forecasts"].values()] == [69, 68]


def test_real_intervals_and_sensor_depth(station):
    from longview_sources import at_sensor

    case = station.read(HERE/"windows.json")["seasons"]["summer"]
    profile = case["profiles"][0]
    real, possible = station.agency_hours(profile)
    assert min(real) == possible[0] > profile["available"]
    assert max(real) == profile["cycle"]+72*station.H
    profile["available"] = min(real)
    with pytest.raises(AssertionError):
        station.agency_hours(profile)
    assert at_sensor(list(range(10)), [5]*10, 3.465) == [5, 5, 5]
    assert at_sensor(list(range(10)), [5]*10, 10) is None


def test_common_means_are_complete_and_matched(station):
    row = {t*station.H: dict(observed=18.5, held=19) for t in range(24)}
    allowed = set(row)
    assert 1 not in station.daily(row, allowed | {station.DAY})
    row.pop(0)
    assert not station.daily(row, set(row))
    for i in range(1, 4):
        row.pop(station.H*i)
    assert station.daily(row, allowed) == {0: dict(observed=18.5, held=19)}
    row.pop(4*station.H)
    assert not station.daily(row, allowed)
    assert [station.within(t) for t in (3.99, 4, 18.5, 18.51)] == [False, True, True, False]
    trial = [(c, 1, dict(observed=19., held=18.)) for c in range(7)]
    mistakes = station.mistakes(trial, ["held"])
    assert mistakes["held"]["missed"] == 7 and mistakes["unique"] == 1
    assert not any(mistakes["supported"])


def test_coverage_and_depth_limits(station):
    study = station.calculate(station.read(HERE/"windows.json"))
    station.compare(study, station.read(HERE/"scores.json"))
    assert not any(study[k] for k in ("memory", "official", "habitat"))
    for delay in ("2", "6"):
        item = study["cases"]["summer-"+delay]
        assert item["origins"][4]["n"] == 50
        assert sum(x["covers_full"] for x in item["origins"]) == 1
        assert sum(x["covers_competitor"] for x in item["origins"]) == 4
        common = item["common"]["1-3"]
        assert common["profile_minimum_rms"] < common["memory"]["rmse"] < common["noaa"]["rmse"]
        assert item["thermal"]["dates"]["unique"] == 27
        assert item["thermal"]["failed"] == ["insufficient crossing dates"]


def test_snapshot_keeps_boundary_and_gauge_distinct(station):
    locations = station.read(HERE/"locations.json")["sites"]
    assert locations["9449880"]["role"] == "stage"
    assert not locations["9449880"]["on_map"]
    old = locations["9446807"]
    assert old["removed"].startswith("1996-12-05")
    assert not old["fetched"] and not old["outlook"]
    assert old["to_config"]["length_m"] > old["off_m"]
    assert old["used"]["section"] != old["at_gauge"]["section"]
    for site in ("9447130", "9445958", "9446484"):
        row = locations[site]
        assert row["outlook"] and row["fetched"]
        assert row["used"]["section"] == row["at_gauge"]["section"]
        assert row["used"]["channel"] == row["at_gauge"]["channel"]
