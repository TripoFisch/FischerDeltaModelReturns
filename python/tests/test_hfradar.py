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
        f.createVariable(name, "d", (name,))[:] = values
    for name in ("water_u", "water_v"):
        f.createVariable(name, "f", ("time", "latitude", "longitude"))[:] = .2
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
