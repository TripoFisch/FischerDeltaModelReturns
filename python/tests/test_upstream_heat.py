"""Check thermometer eligibility, isolation of the held period and reproducible comparisons."""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/upstream_heat_20261227"


@pytest.fixture
def station(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import paired_sources
    import arrival
    import official
    import habitat

    return paired_sources, arrival, official, habitat


def test_sources_and_delay(station):
    src, trial, *_ = station
    assert src.evaluate(src.read(HERE / "dodson.json")) == src.read(HERE / "coverage.json")
    before = {i * src.H: float(i) for i in range(72)}
    cutoff = 71 * src.H
    normal = {t: 1.0 for t in before}
    first = trial.signal(before, normal, cutoff)
    assert first["features"] == [58.5, 36.0]
    assert first == trial.signal(before | {cutoff + src.H: 999}, normal, cutoff)
    for t in (71, 70, 69):
        del before[t * src.H]
    assert trial.signal(before, normal, cutoff) is None


def test_unapproved_dodson_hour_and_duplicate(station):
    src, *_ = station
    start = src.start(2020, "06-01")
    ref = dict(url=f"https://api.waterdata.usgs.gov/?monitoring_location_id={src.SITE}&parameter_code=00010"
                   "&time=2020-06-01T00:00Z/2020-06-01T00:59:59Z")
    row = dict(monitoring_location_id=src.SITE, parameter_code="00010", statistic_id="00011",
               unit_of_measure="degC", time_series_id="test", time=src.utc(start), qualifier=None,
               approval_status="Provisional", value=18.5)
    doc = dict(links=[], numberReturned=1, features=[dict(properties=row)])
    assert src.parse(doc, ref, start, start + src.H)["hours"] == [None]
    with pytest.raises(AssertionError):
        src.parse(doc | dict(numberReturned=2, features=doc["features"] * 2), ref, start, start + src.H)


def test_no_future_year_in_calendar_or_fit(station):
    src, trial, *_ = station
    ref = list(range(2016, 2022))
    inputs = {str(year): {"hours": [year % 100] * 120} for year in ref}
    assert trial.calendar(inputs, ref)[src.DAY] == 18.5
    with pytest.raises(AssertionError):
        trial.calendar(inputs, ref + [2022])
    with pytest.raises(AssertionError):
        trial.fit([dict(year=y) for y in ref + [2022]] * 10)


def test_complete_dates_and_matched_samples(station):
    src, trial, agency, habitat = station
    c = 3 * src.H
    forecast = {name: 19.0 for name in trial.METHODS}
    hours = {src.DAY + i * src.H: (18.0 if i < 20 else None, forecast) for i in range(24)}
    assert dict(habitat.daily(c, hours))[1][2] == 18
    del hours[src.DAY + 23 * src.H]
    assert not list(habitat.daily(c, hours))
    original = src.read(HERE / "profiles.json")["profiles"]
    assert {str(c) for season, c in agency.origins()} == set(original)
    for item in original.values():
        matched, hours = agency.agency_hours(item)
        assert matched and set(matched) <= set(hours)
        assert all(item["available"] < t <= item["cycle"] + 3 * src.DAY for t in matched)


def test_three_results_from_same_inputs(station):
    src, trial, agency, habitat = station
    expected = src.read(HERE / "arrival.json")
    official = src.read(HERE / "agency.json")
    daily = src.read(HERE / "daily.json")
    profiles = src.read(HERE / "profiles.json")["profiles"]
    rule = habitat.fishing.load(HERE.parents[2] / "regions/columbia")["fall_chinook_buoy10"]
    for name, result, hours in trial.trials():
        assert result == expected[name]
        assert not result["decision"]["passed"]
        assert habitat.evaluate(result["starts"], hours, rule) == daily[name]
        assert daily[name]["failures"]
        cycles = [c for season, c in agency.origins() if name.startswith(season)]
        assert agency.evaluate(profiles, hours, cycles) == official[name]
        assert bool(official[name]["failures"]) == name.startswith("early")
