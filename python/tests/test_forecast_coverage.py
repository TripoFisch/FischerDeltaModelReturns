"""Coverage clocks and extents are metadata, not supplied forcing or finite values."""

from copy import deepcopy
import struct

import pytest

from fdmr_runner.forecast_coverage import Axis, Window, assess
from fdmr_runner.dsm2_coverage import field_header

DAY = 86400
ORIGIN = 1796526000  # 2026-12-06T03:00:00Z


def result(window, native, published, **kwargs):
    return assess(window, {"flow": native}, {"flow": published}, **kwargs)["fields"]["flow"]


def test_retained_317_hour_carrier_reports_19_hour_shortfall_without_clipping_request():
    w = Window(ORIGIN, 14 * DAY)
    native = Axis(ORIGIN - DAY, 300, (317 * 3600 + DAY) // 300 + 1)
    published = [Axis(ORIGIN, 900, 317 * 4 + 1)]
    before = deepcopy((w, native, published))
    got = result(w, native, published)
    assert got["native"]["last_supported_target_utc_s"] == ORIGIN + 317 * 3600
    assert got["native_and_published"]["missing_tail_s"] == 19 * 3600
    assert got["native"]["supported_targets"] == 317 * 4
    assert w.metadata()["last_target_utc_s"] == ORIGIN + 336 * 3600
    with pytest.raises(ValueError, match="record extents"):
        result(w, native, published, strict=True)
    assert (w, native, published) == before


def test_aged_carrier_does_not_acquire_a_new_endpoint():
    native = Axis(ORIGIN, 900, 336 * 4 + 1)
    assert result(Window(ORIGIN, 14 * DAY), native, [native], strict=True)["native"]["status"] == "complete"
    got = result(Window(ORIGIN + 3 * 3600, 14 * DAY), native, [native])
    assert got["native_and_published"]["missing_tail_s"] == 3 * 3600
    assert native.start_utc_s == ORIGIN


@pytest.mark.parametrize("origin", [ORIGIN, 1772928000, 1793491200])
def test_utc_duration_does_not_follow_local_dst_or_pst_midnight(origin):
    assert Window(origin, 14 * DAY).metadata()["last_target_utc_s"] - origin == 336 * 3600


@pytest.mark.parametrize("args", [(ORIGIN + 1, DAY), (ORIGIN, DAY + 1), (ORIGIN, -900), (ORIGIN, DAY, 0)])
def test_explicit_requests_are_never_silently_rounded(args):
    with pytest.raises(ValueError):
        Window(*args)


def test_inclusive_native_endpoint_and_right_open_published_endpoint_are_separate():
    got = result(Window(ORIGIN, 3600), Axis(ORIGIN, 300, 13), [Axis(ORIGIN, 900, 4)])
    assert got["native"]["status"] == "complete"
    assert got["published"]["missing_targets"] == 1
    assert got["published"]["missing_tail_s"] == 900


def test_full_ec_header_does_not_cover_short_native_ec_or_validate_finite_values():
    full, short = Axis(ORIGIN, 900, 5), Axis(ORIGIN, 900, 3)
    got = assess(Window(ORIGIN, 3600), {"flow": full, "ec": short}, {"flow": [full], "ec": [full]})
    assert got["fields"]["flow"]["native_and_published"]["status"] == "complete"
    assert got["fields"]["ec"]["published"]["status"] == "complete"
    assert got["fields"]["ec"]["native_and_published"]["missing_targets"] == 2
    assert got["finite_values"] == "not_assessed" and got["source_validity"] == "unknown"
    assert got["input_available_by"] is None and got["scope"] == "record-extent-only"


def test_absent_misaligned_gapped_and_duplicate_records_are_not_support():
    window = Window(ORIGIN, 3600)
    full = Axis(ORIGIN, 900, 5)
    assert result(window, None, [full])["native_and_published"]["supported_targets"] == 0
    assert result(window, Axis(ORIGIN + 1, 900, 5), [full])["native"]["supported_targets"] == 0
    gap = [Axis(ORIGIN, 900, 2), Axis(ORIGIN + 2700, 900, 2)]
    assert result(window, full, gap)["published"]["missing_intervals"] == [
        {"first_utc_s": ORIGIN + 1800, "last_utc_s": ORIGIN + 1800, "count": 1}]
    duplicated = result(window, full, [full, full])
    assert duplicated["overlapping_published_targets"] == 4
    assert duplicated["published"]["supported_targets"] == 0
    with pytest.raises(ValueError):
        result(window, full, [full, full], strict=True)


def fdf_bytes():
    def string(value):
        value = value.encode()
        return struct.pack("<H", len(value)) + value
    return (b"FDF1" + struct.pack("<HH", 1, 0) + string("network")
            + struct.pack("<BIIIqIH", 1, 1, 1, 2, ORIGIN, 900, 1)
            + string("flow_up") + string("m3/s") + struct.pack("<Bdd", 0, 1., 0.)
            + struct.pack("<ff", float("nan"), 123.))


def test_header_extent_does_not_read_or_claim_finite_values(tmp_path):
    path = tmp_path / "day.fdf"
    raw = fdf_bytes()
    path.write_bytes(raw)
    assert field_header(path, "network") == (Axis(ORIGIN, 900, 2), {"flow_up": "m3/s"})
    assert path.read_bytes() == raw
    with pytest.raises(ValueError, match="inconsistent"):
        field_header(path, "other")
    path.write_bytes(raw[:-1])
    with pytest.raises(ValueError, match="payload size"):
        field_header(path, "network")
