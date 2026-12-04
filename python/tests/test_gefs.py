"""GEFS interval semantics, coherent archives, and strict availability."""

import hashlib
import io
import json
from datetime import datetime, timezone
from urllib.error import HTTPError

import numpy as np
import pytest

from fdmr_adapters import gefs

ISSUE = int(datetime(2026, 11, 17, tzinfo=timezone.utc).timestamp())
AREA = [{"site": "catchment:test", "box": [-122, 38, -121, 39]}]


def sample(start, end, values, selections=None):
    return gefs.Sample(start * 3600, end * 3600, np.array(values, dtype=float),
                       np.array([1, .5])[:len(values)], selections or {"a": np.arange(len(values))}, "fixed-grid")


def test_cumulative_then_reset_deaccumulates_before_weighted_mean():
    records = [sample(0, 3, [2, 4]), sample(0, 6, [5, 7]), sample(6, 9, [1, 2]), sample(6, 12, [3, 6])]
    start, end, depths, coverage = gefs.intervals(records)
    np.testing.assert_array_equal(start / 3600, [0, 3, 6, 9])
    np.testing.assert_array_equal(end / 3600, [3, 6, 9, 12])
    np.testing.assert_allclose(depths[:, 0], [8 / 3, 3, 4 / 3, 8 / 3])
    assert depths.sum() == pytest.approx((8 + .5 * 13) / 1.5)
    assert coverage["selected_cells"] == {"a": 2}


@pytest.mark.parametrize("records,match", [
    ([sample(0, 6, [3]), sample(0, 12, [2])], "decreased"),
    ([sample(0, 6, [1]), sample(12, 18, [2])], "gap"),
    ([sample(6, 12, [2])], "initial"),
    ([sample(0, 6, [1]), sample(3, 12, [2])], "overlap"),
    ([sample(0, 6, [1]), sample(0, 6, [2])], "duplicate"),
])
def test_cumulative_errors_never_fabricate_precipitation(records, match):
    with pytest.raises(ValueError, match=match):
        gefs.intervals(records)


def test_changing_missing_cells_not_renormalized_or_zero_filled():
    records = [sample(0, 3, [0, np.nan]), sample(0, 6, [3, 6]), sample(6, 12, [0, 0])]
    _, _, depth, coverage = gefs.intervals(records)
    assert np.isnan(depth[0, 0]) and np.isnan(depth[1, 0])
    assert depth[2, 0] == 0  # genuine measured/forecast zero remains valid
    assert coverage["valid_cells"] == [[1], [1], [2]]


@pytest.mark.parametrize("value,unit,seconds", [(6, 1, 21600), (120, 0, 7200), (2, 10, 21600), (1, 11, 21600), (21600, 13, 21600)])
def test_fixed_grib_step_units(value, unit, seconds):
    assert gefs.step_seconds(value, unit) == seconds


def test_calendar_step_unit_rejected():
    with pytest.raises(ValueError, match="time unit"):
        gefs.step_seconds(1, 3)


def frame():
    return b"GRIB\0\0\0\2" + (20).to_bytes(8, "big") + b"7777"


class Files:
    def __init__(self, absent=None, corrupt=None):
        self.absent, self.corrupt, self.calls = absent, corrupt, []

    def __call__(self, url, *, reply_headers, **kwargs):
        self.calls.append((url, kwargs.get("byte_range")))
        if self.absent and self.absent in url:
            raise HTTPError(url, 404, "not posted", {}, None)
        if url.endswith(".idx"):
            return b"1:0:d=2026111700:TMP:surface:6 hour fcst\n2:20:d=2026111700:APCP:surface:0-6 hour acc fcst\n3:40:d=2026111700:ACPCP:surface:0-6 hour acc fcst\n"
        reply_headers.update({"content-range": "bytes 20-39/60", "last-modified": "Tue, 17 Nov 2026 03:00:00 GMT"})
        return b"bad file" if self.corrupt and self.corrupt in url else frame()


def fake_decode(data, issue, member, lead, areas):
    return gefs.Sample((lead - 6) * 3600, lead * 3600, np.array([float(lead)]), np.array([1.]),
                       {area["site"]: np.array([0]) for area in areas}, "fixed-grid")


def test_archive_resume_is_one_issue_and_keeps_original_receipts(tmp_path):
    files = Files(absent="gep01")
    now = ISSUE + 8 * 3600
    archive = gefs.Archive(tmp_path, get=files, clock=lambda: now, decoder=fake_decode)
    incomplete = archive.collect(ISSUE, AREA, horizon_hours=12, members=("c00", "p01"))
    assert not incomplete.complete
    assert np.isfinite(incomplete.precipitation_mm[0]).all()
    assert np.isnan(incomplete.precipitation_mm[1]).all()
    first = incomplete.manifest["sources"]["c00-006"]
    assert first["source_modified_at"] == ISSUE + 3 * 3600
    now += 3600
    files.absent = None
    files.calls.clear()
    complete = archive.collect(ISSUE, AREA, horizon_hours=12, members=("c00", "p01"))
    assert complete.complete and complete.complete_at == now
    assert complete.manifest["sources"]["c00-006"] == first
    assert all("gep01" in url for url, _ in files.calls)
    assert not complete.eligible(now, now + 2 * 3600)  # reduced diagnostic is never operational
    assert gefs.load_cycle(complete.directory).complete
    files.calls.clear()
    assert archive.collect(ISSUE, AREA, horizon_hours=12, members=("c00", "p01")).complete_at == now
    assert not files.calls


def test_corrupt_member_or_cache_remains_missing(tmp_path):
    files = Files(corrupt="gep01")
    archive = gefs.Archive(tmp_path, get=files, clock=lambda: ISSUE + 3600, decoder=fake_decode)
    cycle = archive.collect(ISSUE, AREA, horizon_hours=6, members=("c00", "p01"))
    assert not cycle.complete and np.isnan(cycle.precipitation_mm[1]).all()
    receipt = cycle.manifest["sources"]["c00-006"]
    source = tmp_path / "2026111700" / "records" / f"{receipt['sha256']}.grib2"
    source.write_bytes(b"damaged cache")
    cycle = archive.collect(ISSUE, AREA, horizon_hours=6, members=("c00", "p01"))
    assert not cycle.complete and np.isnan(cycle.precipitation_mm).all()
    assert any("hash mismatch" in e["error"] for e in cycle.manifest["errors"])


def test_request_budget_bounds_failure(tmp_path):
    files = Files()
    cycle = gefs.Archive(tmp_path, get=files, clock=lambda: ISSUE + 3600, decoder=fake_decode).collect(
        ISSUE, AREA, horizon_hours=12, members=("c00", "p01"), max_requests=1, workers=1)
    assert len(files.calls) == 1 and not cycle.complete
    assert np.isnan(cycle.precipitation_mm).all()


def test_index_rejects_ambiguous_or_unbounded_accumulation():
    index = Files()("file.idx", reply_headers={})
    assert gefs.apcp_range(index) == (20, 40, "2:20:d=2026111700:APCP:surface:0-6 hour acc fcst")
    with pytest.raises(ValueError, match="exactly one"):
        gefs.apcp_range(index.replace(b"ACPCP", b"APCP"))
    with pytest.raises(ValueError, match="increasing"):
        gefs.apcp_range(index.replace(b"3:40:", b"3:19:"))


def complete_cycle(directory, issue=ISSUE):
    starts = issue + np.arange(64) * 21600
    depths = np.broadcast_to(np.arange(1, 32)[:, None, None] * 6., (31, 64, 1)).copy()
    buffer = io.BytesIO()
    np.savez_compressed(buffer, interval_start=starts, interval_end=starts + 21600, precipitation_mm=depths)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "precipitation.npz").write_bytes(buffer.getvalue())
    manifest = {"schema": 1, "issue": issue, "members": list(gefs.MEMBERS), "areas": AREA,
                "horizon_hours": 384, "status": "complete", "complete_at": issue + 8 * 3600,
                "arrays_sha256": hashlib.sha256(buffer.getvalue()).hexdigest()}
    (directory / "manifest.json").write_text(json.dumps(manifest))
    return gefs.load_cycle(directory)


def test_capture_and_import_cutoffs_and_stale_forecast_rejected(tmp_path):
    cycle = complete_cycle(tmp_path)
    assert not cycle.eligible(ISSUE + 7 * 3600, ISSUE + 336 * 3600)
    assert cycle.eligible(ISSUE + 8 * 3600, ISSUE + 344 * 3600)
    cycle.manifest["imported_at"] = ISSUE + 10 * 3600
    assert not cycle.eligible(ISSUE + 9 * 3600, ISSUE + 345 * 3600)
    assert cycle.eligible(ISSUE + 10 * 3600, ISSUE + 346 * 3600)
    assert not cycle.eligible(ISSUE + 49 * 3600, ISSUE + 385 * 3600)
    assert not cycle.eligible(ISSUE + 10 * 3600, ISSUE + 385 * 3600)


def test_hourly_allocation_conserves_depth_and_never_fills_missing_edges(tmp_path):
    cycle = complete_cycle(tmp_path)
    hourly = cycle.hourly("catchment:test", ISSUE, 384)
    np.testing.assert_allclose(hourly.sum(axis=1), cycle.precipitation_mm.sum(axis=1)[:, 0])
    np.testing.assert_allclose(hourly[:, :6], np.broadcast_to(np.arange(1, 32)[:, None], (31, 6)))
    edge = cycle.hourly("catchment:test", ISSUE - 1800, 386)
    assert np.isnan(edge[:, 0]).all() and np.isnan(edge[:, -2:]).all()
    np.testing.assert_allclose(edge[:, 1:384], hourly[:, :383])
    cycle.precipitation_mm[0, 2, 0] = np.nan
    assert np.isnan(cycle.hourly("catchment:test", ISSUE, 24)[0, 12:18]).all()
    assert np.isfinite(cycle.hourly("catchment:test", ISSUE, 24)[1:, :]).all()


def test_compact_archive_does_not_require_raw_grib_and_rejects_tampering(tmp_path):
    cycle = complete_cycle(tmp_path)
    assert cycle.complete
    (tmp_path / "precipitation.npz").write_bytes(b"wrong")
    with pytest.raises(ValueError, match="hash mismatch"):
        gefs.load_cycle(tmp_path)


def test_latest_uses_matching_areas_and_captured_issue_only(tmp_path):
    archive = gefs.Archive(tmp_path)
    directory = archive._directory(ISSUE, AREA, 384)
    complete_cycle(directory)
    assert archive.latest(AREA, as_of=ISSUE + 7 * 3600, required_end=ISSUE + 343 * 3600) is None
    assert archive.latest(AREA, as_of=ISSUE + 8 * 3600, required_end=ISSUE + 344 * 3600).issue == ISSUE
    other = [{"site": "catchment:test", "box": [-123, 38, -122, 39]}]
    assert archive.latest(other, as_of=ISSUE + 8 * 3600, required_end=ISSUE + 344 * 3600) is None


def grib():
    ec = pytest.importorskip("eccodes")
    handle = ec.codes_grib_new_from_samples("regular_ll_sfc_grib2")
    try:
        settings = {"centre": "kwbc", "Ni": 720, "Nj": 361, "latitudeOfFirstGridPointInDegrees": 90,
                    "latitudeOfLastGridPointInDegrees": -90, "longitudeOfFirstGridPointInDegrees": 0,
                    "longitudeOfLastGridPointInDegrees": 359.5, "iDirectionIncrementInDegrees": .5,
                    "jDirectionIncrementInDegrees": .5, "dataDate": 20261117, "dataTime": 0,
                    "productDefinitionTemplateNumber": 11, "discipline": 0, "parameterCategory": 1,
                    "parameterNumber": 8, "perturbationNumber": 0, "numberOfForecastsInEnsemble": 30,
                    "stepType": "accum", "stepUnits": 1, "startStep": 0, "endStep": 6}
        for key, value in settings.items():
            ec.codes_set(handle, key, value)
        ec.codes_set_values(handle, np.broadcast_to(np.arange(361)[:, None], (361, 720)).ravel())
        return ec.codes_get_message(handle)
    finally:
        ec.codes_release(handle)


def test_real_grib_longitude_wrap_area_weighting_and_nearest_policy():
    data = grib()
    areas = [{"site": "two", "box": [-121.5, 38, -121.5, 38.5]},
             {"site": "none", "box": [-121.2, 38.2, -121.1, 38.3]},
             {"site": "nearest", "points": [[-121.2, 38.2]], "radius_m": 100, "nearest": True}]
    record = gefs.decode(data, ISSUE, "c00", 6, areas)
    _, _, depth, coverage = gefs.intervals([record])
    expected = np.average([103, 104], weights=np.cos(np.deg2rad([38.5, 38])))
    assert depth[0, 0] == pytest.approx(expected)
    assert np.isnan(depth[0, 1]) and depth[0, 2] == 104
    assert coverage["selected_cells"] == {"two": 2, "none": 0, "nearest": 1}
    with pytest.raises(ValueError, match="member"):
        gefs.decode(data, ISSUE, "p01", 6, areas)
    with pytest.raises(ValueError, match="issue"):
        gefs.decode(data, ISSUE + 21600, "c00", 6, areas)
    with pytest.raises(ValueError, match="validity"):
        gefs.decode(data, ISSUE, "c00", 12, areas)


def test_single_message_frame_rejects_truncation_or_multiple_records():
    with pytest.raises(ValueError, match="GRIB2"):
        gefs._grib_frame(frame() + frame())
    with pytest.raises(ValueError, match="GRIB2"):
        gefs._grib_frame(frame()[:-1])


def test_collector_lock_is_released_after_failure(tmp_path):
    lock = tmp_path / "collect.lock"
    with pytest.raises(ValueError, match="interruption"):
        with gefs._collection_lock(lock):
            with pytest.raises(RuntimeError, match="already running"):
                with gefs._collection_lock(lock):
                    pytest.fail("concurrent collection entered")
            raise ValueError("interruption")
    with gefs._collection_lock(lock):
        assert lock.is_file()  # stale filename never means a stale held lock


def test_corrupt_latest_falls_back_with_error_receipt_and_all_bad_returns_none(tmp_path):
    archive = gefs.Archive(tmp_path, clock=lambda: ISSUE + 14 * 3600)
    older = complete_cycle(archive._directory(ISSUE, AREA, 384))
    newest = complete_cycle(archive._directory(ISSUE + 6 * 3600, AREA, 384), ISSUE + 6 * 3600)
    (newest.directory / "precipitation.npz").write_bytes(b"corrupt")
    selected = archive.latest(AREA, as_of=ISSUE + 14 * 3600, required_end=ISSUE + 350 * 3600)
    assert selected.issue == ISSUE
    assert len(archive.read_errors) == 1 and archive.read_errors[0]["issue"] == ISSUE + 6 * 3600
    assert selected.selection_errors == tuple(archive.read_errors)
    (older.directory / "manifest.json").write_text("null")
    assert archive.latest(AREA, as_of=ISSUE + 14 * 3600, required_end=ISSUE + 350 * 3600) is None
    assert len(archive.read_errors) == 2
