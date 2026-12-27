"""Exercise the Columbia observation limits, paired controls and decisions without network access."""

from pathlib import Path
from math import exp

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/columbia_thermal_20261227"


@pytest.fixture
def assay(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import intake_columbia
    import longview_sources
    import longview
    import thermal_changes

    return intake_columbia, longview_sources, longview, thermal_changes


def test_identity_flags_and_no_rounding(assay):
    source, *_ = assay
    url = "https://example.org/?station=1&product=water_temperature&units=metric&time_zone=gmt&interval=h"

    def point(clock, flag):
        return {"t": "2026-08-01 " + clock, "v": "20.3", "f": flag}

    data = dict(
        metadata=dict(id="1"),
        data=[point("03:00", "0,0,0"), point("03:06", "0,0,0"), point("04:00", "0,1,0")],
    )
    assert source.coops(data, "1", url) == (
        {source.instant("2026-08-01T03:00Z"): 20.3},
        {"flagged_or_empty": 1},
    )
    with pytest.raises(AssertionError):
        source.coops(data, "1", url.replace("metric", "english"))
    data["data"].append(data["data"][0])
    with pytest.raises(AssertionError):
        source.coops(data, "1", url)


def test_exact_immersion_and_profile_limits(assay):
    _, field, model, _ = assay
    centres = list(range(1, 11))
    temperatures = [18.0, 19.0, 20.0, 19.5, 19.0, 20.0, 19.0, 22.0, 20.0, 19.0]
    assert field.at_sensor(centres, temperatures, 3.5) == [19.75, 18.0, 22.0]
    assert field.at_sensor(centres, temperatures, 0.4) is None
    assert model.bounds(19, 18, 22) == (0, 3)
    assert model.bounds(23, 18, 22) == (1, 5)
    temperatures[6] = float("nan")
    assert field.at_sensor(centres, temperatures, 3.5) is None


def test_strict_publication_and_expiration(assay):
    src, _, model, _ = assay
    h = src.H
    profile = dict(
        cycle=0, available=4 * h, end=72 * h, eligible=68, predictions=[[5 * h, 10, 9, 10], [72 * h, 8, 7, 9]]
    )
    values, times = model.agency_hours(profile)
    assert times[0] == 5 * h and list(values) == [5 * h, 72 * h]
    assert model.agency_hours(dict(cycle=0, unavailable=True)) == ({}, [])
    for bad in (4, 73, 5):
        with pytest.raises(AssertionError):
            model.agency_hours(profile | dict(predictions=[*profile["predictions"], [bad * h, 10, 9, 10]]))


def test_no_later_reading_can_enter(assay):
    src, _, model, trial = assay
    c = src.instant("2026-08-01T03:00Z")
    h = src.H
    hourly = {c + i * h: 19.0 for i in range(-80, 337)}
    climate = {model.hour_key(t): [6, 17] for t in hourly}
    base, x = model.predict(hourly, climate, c, 6)
    assert len(x) == 336 and base["n"] == 72
    assert x[c + h]["memory"] == pytest.approx(17 + 2 * exp(-7 / 336))
    shifted = {t: (v if t <= c - 6 * h else 24.0) for t, v in hourly.items()}
    assert model.predict(shifted, climate, c, 6) == (base, x)
    assert trial.daily(shifted, base, x) == trial.daily(hourly, base, x)
    past = {t: v for t, v in hourly.items() if t < c - 8 * h}
    assert not model.predict(past, climate, c, 6)[1]
    climate[model.hour_key(c + 336 * h)] = [5, 17]
    assert not model.predict(hourly, climate, c, 6)[1]


def test_daily_cycle_and_heat_band(assay):
    src, _, model, trial = assay
    h = src.H
    last = src.instant("2026-06-04T20:00Z")
    data = {last - i * h: 19 + i * 0.1 for i in range(24)}
    targets = {last + i * h: {} for i in range(7, 343)}
    status = {"last": src.utc(last)}
    out = trial.daily(data, status, targets)
    assert out[last + 7 * h]["repeat"] == data[last - 17 * h]
    assert out[last + 24 * h]["repeat"] == data[last]
    assert out[last + 336 * h]["repeat"] == data[last]
    del data[last - 23 * h]
    assert not trial.daily(data, status, targets)
    assert list(map(model.category, [17.9, 18.0, 20.49, 20.5])) == [0, 1, 1, 2]
    p = dict(held=19, seasonal=20.5, memory=20, repeat=21)
    transitions = trial.transitions([(1, 4, 20.5, p), (2, 4, 20.5, p), (3, 5, 19, p)])
    assert transitions["into"] == dict(n=2, hours=1, errors=dict(held=2, seasonal=0, memory=2, repeat=0))
    assert transitions["out"]["n"] == 0


def test_longview_common_pairs_and_negative_controls(assay):
    src, _, model, _ = assay
    inventory = src.read(HERE / "inventory.json")
    assert [k for k, v in inventory["coops"].items() if v["advance"]] == ["9440422"]
    assert inventory["tidal_quality"] == ["depth"]
    out = model.calculate(src.read(HERE / "windows.json"))
    model.compare(out, src.read(HERE / "scores.json"))
    assert not out["propose_thermometer"] and not out["propose_comparison"]
    for key, item in out["cases"].items():
        assert all(o["covers_full"] and o["covers_competitor"] for o in item["origins"])
        paired = item["common"]["1-3"]
        assert paired["n"] == paired["distinct_hours"] == (414 if key.startswith("summer") else 275)
        assert paired["profile_minimum_rms"] <= paired["noaa"]["rmse"] <= paired["profile_maximum_rms"]
        assert item["days"]["8-14"]["n"] > item["days"]["8-14"]["distinct_hours"]
        assert not item["memory_gate"]["passed"]
        assert item["agency_gate"]["passed"] == (key == "summer-2")


def test_separate_calendar_windows_and_sparse_year(assay):
    src, _, model, trial = assay
    out = trial.run(src.read(HERE / "seasonal-inputs.json"))
    model.compare(out, src.read(HERE / "seasonal-scores.json"))
    assert not out["propose"]
    for key, row in out["cases"].items():
        assert "temperature error" in row["failed"]
        assert row["years"]["2025"]["eligible"] == key.startswith("late")
        if key.startswith("early"):
            changes = row["changes"]["8-14"]["into"]
            assert changes["hours"] == 393
            assert changes["n"] == changes["errors"]["repeat"] == 711
