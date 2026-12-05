import io
import json
from types import SimpleNamespace
from urllib.error import HTTPError

import numpy as np
import pytest
from scipy.io import netcdf_file

from fdmr_adapters import hfradar


def netcdf(times=(100., 200.), lat=(37., 38.), lon=(-123., -122.)):
    buf = io.BytesIO()
    f = netcdf_file(buf, "w")
    for name, values in (("time", times), ("latitude", lat), ("longitude", lon)):
        f.createDimension(name, len(values))
        var = f.createVariable(name, "d", (name,))
        var[:] = values
        var.units = {"time": "seconds since 1970-01-01", "latitude": "degrees_north", "longitude": "degrees_east"}[name]
    for name in ("water_u", "water_v"):
        var = f.createVariable(name, "f", ("time", "latitude", "longitude"))
        var[:] = .2
        var.units = "m s-1"
    f.flush()
    result = buf.getvalue()
    f.close()
    return result


def test_fetch_records_request_and_validates_geometry(monkeypatch):
    payload = netcdf()
    monkeypatch.setattr(hfradar.http, "request", lambda *a, **k: payload)
    result = hfradar.fetch("https://user:secret@example.org/erddap", "radar", (37, 38, -123, -122), 24)
    assert result.provenance["payload_bytes"] == len(payload)
    assert result.provenance["returned_window"] == [100, 200]
    assert "secret" not in result.provenance["url"]
    assert result.u.shape == (2, 2, 2)
    with pytest.raises(ValueError, match="geometry"):
        hfradar.parse_nc(netcdf(lat=(38., 37.)))


def test_http_error_retains_bounded_provider_evidence(monkeypatch):
    calls = []
    def request(url, **kwargs):
        calls.append(url)
        raise HTTPError(url, 404, "Not Found", {}, io.BytesIO(b"no matching data\n" + b"x" * 3000))
    monkeypatch.setattr(hfradar.http, "request", request)
    with pytest.raises(hfradar.RadarFetchError) as caught:
        hfradar.fetch("https://example.org/erddap", "radar", (37, 38, -123, -122), 14)
    assert len(calls) == 1
    assert caught.value.details["http_status"] == 404
    assert len(caught.value.details["error_excerpt"]) == 2048
    assert caught.value.details["error_excerpt"].startswith("no matching data ")


def test_failed_refresh_preserves_cache_and_success_replaces_status(tmp_path, monkeypatch):
    cache = tmp_path / "radar.npz"
    monkeypatch.setattr(hfradar.time, "time", lambda: 10_000)
    def fetched(times, lat=(37., 38.)):
        return hfradar.Currents(np.array(times), np.array(lat), np.array([-123.]),
                               np.ones((len(times), 2, 1)), np.ones((len(times), 2, 1)), {"fetched_at": 10_000})
    monkeypatch.setattr(hfradar, "fetch", lambda *a: fetched([100., 200.]))
    hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 24, cache)
    before = cache.read_bytes()
    def fail(*args):
        raise RuntimeError("provider unavailable")
    monkeypatch.setattr(hfradar, "fetch", fail)
    with pytest.raises(RuntimeError, match="provider unavailable"):
        hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 24, cache)
    status = json.loads(cache.with_suffix(".status.json").read_text())
    assert status["status"] == "failed_refresh"
    assert status["last_success"]["completed_at"] == 10_000
    assert status["retained_cache_window"] == [100, 200]
    assert cache.read_bytes() == before
    monkeypatch.setattr(hfradar, "fetch", lambda *a: fetched([200., 300.]))
    result = hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 24, cache)
    assert result.t.tolist() == [100, 200, 300]
    assert result.provenance["cached_hours_retained"] == 1
    assert json.loads(cache.with_suffix(".status.json").read_text())["status"] == "success"
    # A grid with the same shape but different coordinates cannot be combined.
    monkeypatch.setattr(hfradar, "fetch", lambda *a: fetched([400., 500.], lat=(37.1, 38.1)))
    result = hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 24, cache)
    assert result.t.tolist() == [400, 500]
    assert result.provenance["grid_changed"]
    # Server changes and damaged receipt files also cannot lend a stale window.
    cache.with_suffix(".status.json").write_text("broken")
    monkeypatch.setattr(hfradar, "fetch", lambda *a: fetched([600., 700.]))
    result = hfradar.fetch_cached("https://mirror.example.org", "radar", (37, 38, -123, -122), 24, cache)
    assert result.t.tolist() == [600, 700]
    assert result.provenance["cached_hours_retained"] == 0


@pytest.mark.parametrize("damage", ["truncated", "missing_member", "invalid_geometry"])
def test_unreadable_cache_attempts_full_refresh_and_preserves_bad_bytes_on_failure(tmp_path, monkeypatch, damage):
    cache = tmp_path / "radar.npz"
    if damage == "truncated":
        cache.write_bytes(b"PK\x03\x04truncated archive")
    else:
        fields = {"box": np.array([37, 38, -123, -122]), "dataset": np.array("radar")}
        if damage == "invalid_geometry":
            fields.update(t=np.array([100., 200.]), lat=np.array([37., 38.]), lon=np.array([-123., -122.]),
                          u=np.ones((2, 1, 2)), v=np.ones((2, 1, 2)))
        np.savez(cache, **fields)
    before = cache.read_bytes()
    calls = []
    def fail(server, dataset, box, hours):
        calls.append(hours)
        raise RuntimeError("provider unavailable")
    monkeypatch.setattr(hfradar, "fetch", fail)
    with pytest.raises(RuntimeError, match="provider unavailable"):
        hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 48, cache)
    assert calls == [48]
    status = json.loads(cache.with_suffix(".status.json").read_bytes())
    assert status["status"] == "failed_refresh" and status["cache_read_error"]["type"]
    assert status["retained_cache_window"] is None
    assert cache.read_bytes() == before

    def recover(server, dataset, box, hours):
        calls.append(hours)
        return hfradar.parse_nc(netcdf())
    monkeypatch.setattr(hfradar, "fetch", recover)
    fresh = hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 48, cache)
    assert calls == [48, 48] and fresh.t.tolist() == [100., 200.]
    assert fresh.provenance["cached_hours_retained"] == 0
    assert fresh.provenance["cache_read_error"] == status["cache_read_error"]
    assert cache.read_bytes() != before
    assert json.loads(cache.with_suffix(".status.json").read_bytes())["status"] == "success"
    with np.load(cache) as stored:
        np.testing.assert_array_equal(stored["u"], fresh.u)


@pytest.mark.parametrize("runner", ["bay", "coast"])
@pytest.mark.parametrize("empty", ["cells", "hours"])
def test_empty_current_comparisons_retain_observation_provenance(runner, empty):
    from fdmr_runner import bay, coast

    provenance = {"window": [3600, 7200], "latest_fetch": {"payload_sha256": "public-response"}}
    radar = hfradar.Currents(np.array([3600., 7200.]), np.array([37.]), np.array([-123.]),
                            np.ones((2, 1, 1)), np.ones((2, 1, 1)), provenance)
    grid = SimpleNamespace(lon=np.array([-123.]), lat=np.array([0. if empty == "cells" else 37.]))
    cfg = {"currents_check": {"server": "s", "dataset": "d", "near_m": 400}}
    result = {"bay": bay, "coast": coast}[runner].currents_check(
        cfg, grid, {0: {"u": np.array([0.]), "v": np.array([0.])}}, 0, radar=radar)
    assert result[empty] == 0
    assert result["observation_provenance"] == provenance


def test_wrapped_transport_failure_records_message_without_inventing_http_fields(tmp_path, monkeypatch):
    cache = tmp_path / "radar.npz"
    def failed_request(*args, **kwargs):
        raise RuntimeError("giving up after HTTP Error 503: Service Unavailable")
    monkeypatch.setattr(hfradar.http, "request", failed_request)
    with pytest.raises(RuntimeError, match="503"):
        hfradar.fetch_cached("https://example.org", "radar", (37, 38, -123, -122), 24, cache)
    error = json.loads(cache.with_suffix(".status.json").read_bytes())["error"]
    assert error == {"message": "giving up after HTTP Error 503: Service Unavailable"}


def native_netcdf(*, packed=False, units="m s-1", time_units="hours since 2026-12-05T00:00:00Z", valid_range=None, swapped=False):
    buf = io.BytesIO()
    f = netcdf_file(buf, "w")
    for name, values, coordinate_units in (("time", [16., 17.], time_units), ("lat", [37.8], "degrees_north"),
                                           ("lon", [-122.6, -122.5], "degrees_east")):
        f.createDimension(name, len(values))
        var = f.createVariable(name, "d", (name,))
        var[:] = values
        var.units = coordinate_units
    for name in ("u", "v", "hdop", "number_of_sites"):
        var = f.createVariable(name, "h" if packed else "f", ("lon", "lat", "time") if swapped else ("time", "lat", "lon"))
        var.units = units if name in ("u", "v") else "count" if name == "number_of_sites" else "1"
        var._FillValue = np.int16(-32767) if packed else np.float32(-32767)
        var[:] = [[[20, -32767]], [[30, 40]]] if packed else [[[.2, -32767]], [[.3, .4]]]
        if packed:
            var.scale_factor = np.float32(.01)
        if valid_range is not None:
            var.valid_range = np.asarray(valid_range, dtype=np.int16 if packed else np.float32)
    f.flush()
    result = buf.getvalue()
    f.close()
    return result


def test_native_packed_and_decoded_currents_have_same_units_masks_and_quality():
    packed = hfradar.parse_nc(native_netcdf(packed=True), provider="ndbc_ncss")
    decoded = hfradar.parse_nc(native_netcdf(), provider="ndbc_ncss")
    np.testing.assert_allclose(packed.u, decoded.u, atol=3e-8)
    assert np.isnan(decoded.u[0, 0, 1])
    np.testing.assert_allclose(decoded.u[1, 0], [.3, .4])
    assert decoded.t[1]-decoded.t[0] == 3600
    assert sorted(decoded.quality) == ["hdop", "number_of_sites"]
    assert np.isnan(decoded.quality["hdop"][0, 0, 1])


def test_packed_valid_range_masks_before_scaling_and_same_shape_swapped_axes_fail():
    value = hfradar.parse_nc(native_netcdf(packed=True, valid_range=[0, 30]), provider="ndbc_ncss")
    assert np.isnan(value.u[1, 0, 1])
    assert value.u[1, 0, 0] == pytest.approx(.3)
    with pytest.raises(ValueError, match="dimensions"):
        hfradar.parse_nc(native_netcdf(swapped=True), provider="ndbc_ncss")


@pytest.mark.parametrize("kwargs,match", [({"units": "knots"}, "velocity units"),
                                           ({"time_units": "hours after yesterday"}, "time units")])
def test_native_unknown_units_fail_closed(kwargs, match):
    with pytest.raises(ValueError, match=match):
        hfradar.parse_nc(native_netcdf(**kwargs), provider="ndbc_ncss")


def test_freshness_uses_latest_finite_pair_not_last_coordinate():
    c = hfradar.parse_nc(native_netcdf(), provider="ndbc_ncss")
    now = c.t[-1]+3600
    assert hfradar.freshness(c, 6, now=now)["age_hours"] == 1
    with pytest.raises(ValueError, match="hours old"):
        hfradar.freshness(c, 6, now=now+6*3600)
    with pytest.raises(ValueError, match="future"):
        hfradar.freshness(c, 6, now=c.t[0])
    c.u[-1] = np.nan
    assert hfradar.freshness(c, 6, now=now)["age_hours"] == 2
    c.v[:] = np.nan
    with pytest.raises(ValueError, match="no finite"):
        hfradar.freshness(c, 6, now=now)


def test_fixed_native_query_requests_quality_and_rejects_unbounded_windows(monkeypatch):
    c = hfradar.parse_nc(native_netcdf(), provider="ndbc_ncss")
    calls = []
    monkeypatch.setattr(hfradar.http, "request", lambda url, **kw: calls.append((url, kw)) or native_netcdf())
    result = hfradar.fetch_window("https://example.org/ncss/grid", "hfradar_uswc_2km", (37, 38, -123, -122), c.t[0], c.t[-1])
    assert "var=hdop" in calls[0][0] and "var=number_of_sites" in calls[0][0]
    assert calls[0][1]["retries"] == 0 and calls[0][1]["timeout"] <= 45
    assert result.provenance["provider"] == "ndbc_ncss"
    with pytest.raises(ValueError, match="at most 24"):
        hfradar.fetch_window("s", "d", (37, 38, -123, -122), 0, 24*3600)


def test_stale_provider_fails_over_without_lending_cache_history(tmp_path, monkeypatch):
    c = hfradar.parse_nc(native_netcdf(), provider="ndbc_ncss")
    now = float(c.t[-1]+3600)
    monkeypatch.setattr(hfradar.time, "time", lambda: now)
    config = {"provider": "ndbc_ncss", "server": "https://native.example", "dataset": "native", "box": [37, 38, -123, -122],
              "max_age_hours": 6, "fallbacks": [{"provider": "erddap", "server": "https://mirror.example", "dataset": "mirror"}]}
    calls = []
    def fetch(server, dataset, box, hours, **kw):
        calls.append(dataset)
        return hfradar.replace(c, t=c.t-24*3600) if dataset == "native" else c
    monkeypatch.setattr(hfradar, "fetch", fetch)
    cache = tmp_path/"radar.npz"
    result = hfradar.fetch_configured(config, 24, cache)
    assert calls == ["native", "mirror"]
    assert [x["status"] for x in result.provenance["attempts"]] == ["failed", "success"]
    assert result.provenance["provider_history_merged"] is False
    assert result.provenance["source"]["dataset"] == "mirror"
    assert len(list(tmp_path.glob("*.npz"))) == 1
    previous = {p.name: p.read_bytes() for p in tmp_path.glob("*.npz")}
    success = json.loads(cache.with_suffix(".status.json").read_text())["last_success"]
    monkeypatch.setattr(hfradar, "fetch", lambda *a, **kw: hfradar.replace(c, u=np.full(c.u.shape, np.nan)))
    with pytest.raises(hfradar.RadarFetchError, match="All explicitly"):
        hfradar.fetch_configured(config, 24, cache)
    assert {p.name: p.read_bytes() for p in tmp_path.glob("*.npz")} == previous
    assert json.loads(cache.with_suffix(".status.json").read_text())["last_success"] == success


def test_provider_switch_fetches_complete_window_and_retains_quality(tmp_path, monkeypatch):
    c = hfradar.parse_nc(native_netcdf(), provider="ndbc_ncss")
    monkeypatch.setattr(hfradar.time, "time", lambda: float(c.t[-1]+3600))
    calls = []
    monkeypatch.setattr(hfradar, "fetch", lambda s, d, b, hours, **kw: calls.append(hours) or c)
    cache = tmp_path/"radar.npz"
    for provider in ("erddap", "ndbc_ncss"):
        value = hfradar.fetch_cached("https://same.example", "d", (37, 38, -123, -122), 48, cache,
                                     provider=provider, max_age_hours=6)
        assert value.provenance["cached_hours_retained"] == 0
    assert calls == [48, 48]
    with np.load(cache) as z:
        assert str(z["provider"]) == "ndbc_ncss"
        np.testing.assert_allclose(z["qc_hdop"], c.quality["hdop"])


def test_native_full_window_chunks_and_rejects_missing_history(monkeypatch):
    monkeypatch.setattr(hfradar.time, "time", lambda: 48*3600)
    calls = []
    missing = False
    def window(server, dataset, box, start, end, **kwargs):
        calls.append((start, end))
        t = np.arange(start, end+1, 3600, dtype=float)
        if missing:
            t = t[1:]
        return hfradar.Currents(t, np.array([37.8]), np.array([-122.5]), np.ones((len(t), 1, 1)),
                               np.ones((len(t), 1, 1)), {"provider": "ndbc_ncss"})
    monkeypatch.setattr(hfradar, "fetch_window", window)
    result = hfradar.fetch("s", "d", (37, 38, -123, -122), 48, provider="ndbc_ncss")
    assert calls == [(3600, 24*3600), (25*3600, 48*3600)]
    assert len(result.t) == 48 and result.provenance["terminal_missing_hours"] == 0
    missing = True
    with pytest.raises(ValueError, match="omits requested historical"):
        hfradar.fetch("s", "d", (37, 38, -123, -122), 48, provider="ndbc_ncss")


def test_native_does_not_accept_a_chunk_after_provider_budget(monkeypatch):
    times = iter([0., 0., 121.])
    monkeypatch.setattr(hfradar.time, "monotonic", lambda: next(times))
    monkeypatch.setattr(hfradar, "fetch_window", lambda *a, **kw: None)
    with pytest.raises(TimeoutError, match="acceptance budget"):
        hfradar.fetch("s", "d", (37, 38, -123, -122), 2, provider="ndbc_ncss")
