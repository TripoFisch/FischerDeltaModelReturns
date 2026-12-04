"""The GEFS fallback preserves source precedence, issue time and runoff mass."""

import hashlib
import json

import numpy as np
import pytest

from fdmr_adapters import gefs
from fdmr_adapters.noaa_weather import NWS_FORECAST
from fdmr_plugins.river_routing import runoff
from fdmr_runner import rain_ensemble, virtual
from fdmr_store import Store, Value

HOUR = 3600
ISSUE = 1794873600  # 2026-11-17 00 UTC
NOW = ISSUE + 12 * HOUR
AREAS = [{"site": "catchment:test", "points": [[-121.5, 38]], "radius_m": 1500., "nearest": True}]


def setup(tmp_path, *, imported_at=NOW - 1, issue=ISSUE):
    gauge = {"id": "test", "name": "test", "catchment": {
        "forecast": {"office": "TEST", "x": 1, "y": 2},
        "area_km2": 100., "lag_h": 2., "cn": {"average": 77.}},
        "weather_ensemble": {"cache": "gefs", "max_issue_age_hours": 48, "areas": AREAS}}
    directory = tmp_path / "gefs" / gefs._stamp(issue) / (gefs.areas_fingerprint(AREAS) + "-h384")
    directory.mkdir(parents=True)
    # Half the members are dry, the others wet: CN(mean rain) is not mean CN(rain).
    precipitation = np.zeros((31, 64, 1))
    precipitation[15:, :, :] = 30.
    ends = issue + np.arange(6, 385, 6) * HOUR
    np.savez_compressed(directory / "precipitation.npz", interval_start=ends - 6 * HOUR,
                        interval_end=ends, precipitation_mm=precipitation)
    manifest = {"schema": 1, "issue": issue, "members": list(gefs.MEMBERS), "areas": AREAS,
                "horizon_hours": 384, "status": "complete", "complete_at": issue + 5 * HOUR,
                "imported_at": imported_at,
                "arrays_sha256": hashlib.sha256((directory / "precipitation.npz").read_bytes()).hexdigest()}
    (directory / "manifest.json").write_text(json.dumps(manifest))
    return gauge, Store(tmp_path / "gauges.sqlite"), directory, manifest


def test_week_two_filled_after_nws_and_measurements_without_changing_spinup(tmp_path):
    gauge, store, _, _ = setup(tmp_path)
    store.put_values("nws-precip", "catchment:test", "precipitation_24h", "mm", [Value(NOW, 24.)])
    store.put_values(NWS_FORECAST, "TEST/1,2", "precipitation", "mm",
                     [Value(NOW + h * HOUR, 2.) for h in range(168)])
    rain, _, _ = virtual._rain_forcing(store, gauge, NOW - 25 * HOUR, 361, NOW, True)
    members, evidence = rain_ensemble.fill(store, gauge, rain, NOW - 25 * HOUR, NOW, True)
    assert np.isnan(members[:, 0]).all()  # no GEFS backfill of unobserved past rain
    np.testing.assert_array_equal(members[:, 1:25], np.ones((31, 24)))
    np.testing.assert_array_equal(members[:, 25:193], np.full((31, 168), 2.))
    np.testing.assert_array_equal(members[:15, 193:], np.zeros((15, 168)))
    np.testing.assert_array_equal(members[15:, 193:], np.full((16, 168), 5.))
    assert evidence["hours"] == 168 and evidence["issue"] == ISSUE
    _, basis = virtual.estimate(store, gauge, NOW, 336, NOW)
    assert basis["rain_missing_hours"] == 0
    assert basis["rain_spin_up_missing_hours"] == 216
    store.close()


def test_memberwise_loss_and_routing_preserve_nonlinearity(tmp_path):
    gauge, store, _, _ = setup(tmp_path)
    members, basis = virtual.estimate_members(store, gauge, NOW, 336, NOW)
    mean, _ = virtual.estimate(store, gauge, NOW, 336, NOW)
    np.testing.assert_array_equal(members[:15], np.zeros((15, 336)))
    np.testing.assert_allclose(mean, members.mean(axis=0), rtol=0, atol=0)
    s = runoff.retention_mm(77)
    expected_wet = runoff.flow_m3s(runoff.storm_runoff([0.] * 240 + [5.] * 336, lambda i: s), 100., 2.)[240:]
    np.testing.assert_allclose(members[15], expected_wet, rtol=0, atol=0)
    mean_rain = runoff.flow_m3s(runoff.storm_runoff([0.] * 240 + [80 / 31] * 336, lambda i: s), 100., 2.)[240:]
    assert not np.allclose(mean, mean_rain)
    assert basis["weather_ensemble"]["members"] == list(gefs.MEMBERS)
    store.close()


@pytest.mark.parametrize("change", ["late", "stale", "corrupt", "incomplete", "wrong_area"])
def test_unavailable_cycle_keeps_missing_explicit(tmp_path, change):
    gauge, store, directory, manifest = setup(tmp_path, imported_at=NOW + 1 if change == "late" else NOW - 1)
    if change == "corrupt":
        (directory / "precipitation.npz").write_bytes(b"broken")
    if change == "incomplete":
        manifest.update(status="incomplete", complete_at=None)
        (directory / "manifest.json").write_text(json.dumps(manifest))
    if change == "wrong_area":
        gauge["weather_ensemble"]["areas"] = [{**AREAS[0], "radius_m": 2000.}]
    now = NOW + 48 * HOUR if change == "stale" else NOW
    flow, evidence = virtual.estimate(store, gauge, now, 336, now)
    assert flow == [0.] * 336
    assert evidence["rain_missing_hours"] == 336
    assert evidence["weather_ensemble"]["status"] == "unavailable"
    store.close()


def test_hindcast_and_partial_origin_hour_never_use_future_rain(tmp_path):
    gauge, store, _, _ = setup(tmp_path)
    q, basis = virtual.estimate(store, gauge, NOW, 336, NOW, use_forecast=False)
    assert q == [0.] * 336 and basis["rain_missing_hours"] == 336
    members, _ = rain_ensemble.fill(store, gauge, [None] * 3, NOW, NOW + 1, True)
    assert np.isnan(members[:, 0]).all() and np.isfinite(members[:, 1:]).all()
    store.close()


@pytest.mark.parametrize("bad", [{"cache": "../outside"}, {"cache": "/outside"}, {"cache": "C:\\outside"},
                                  {"max_issue_age_hours": 49}, {"max_issue_age_hours": float("nan")}, {"source": "other"}])
def test_region_configuration_rejects_invalid_cache_and_age(bad):
    with pytest.raises(ValueError):
        rain_ensemble.configuration({"enabled": True, "source": "gefs", **bad})


@pytest.mark.parametrize("source", ["nwm", "measured"])
def test_members_join_before_nonlinear_clipping_and_mean(tmp_path, monkeypatch, source):
    gauge, store, _, _ = setup(tmp_path)
    gauge["catchment"]["outlet_comid"] = 1
    basis = {"rain_measured_to": None, "rain_forecast_to": None, "rain_missing_hours": 0,
             "rain_spin_up_missing_hours": 0, "weather_ensemble": {"status": "used", "issue": ISSUE, "hours": 3}}
    monkeypatch.setattr(virtual, "estimate_members", lambda *args, **kwargs: (np.array([[0., 0., 0., 0.], [20., 0., 0., 0.]]), basis))
    monkeypatch.setattr(virtual, "nwm_storm", lambda *args, **kwargs: [5., None, None, None] if source == "nwm" else [None] * 4)
    if source == "measured":
        gauge["measured"] = {"source": "usgs", "site": "test"}
        store.put_values("usgs", "test", "discharge", "m3/s", [Value(NOW, 5.)])
    result, _ = virtual.series(store, gauge, NOW, HOUR, 3, NOW)
    assert result == pytest.approx([5., (5 * 23 / 24) / 2, (5 * 22 / 24) / 2])
    store.close()
