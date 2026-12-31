"""Coverage clocks and extents are metadata, not supplied forcing or finite values."""

from copy import deepcopy
from datetime import datetime, time, timedelta, timezone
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


def test_pst_end_after_eliminates_19_hour_carrier_shortfall_and_right_open_miss():
    from fdmr_runner.forecast_coverage import pst_end_after

    # 2026-12-06T00:22Z cycle (Dec 5 16:22 PST) and 2026-12-06T03:00Z research origin (#267)
    for origin in (1796516100, ORIGIN, ORIGIN + 5 * 3600, 1772928000, 1793491200):
        w = Window(origin, 14 * DAY, 900)
        end_pst = pst_end_after(origin + 14 * DAY)
        # Must land on an exact fixed-PST midnight (08:00 UTC) and include the final closed target in right-open [start, end)
        assert datetime.fromtimestamp(end_pst, timezone.utc).time() == time(8)
        assert end_pst >= w.metadata()["last_target_utc_s"] + 900
        published = [Axis(origin, 900, (end_pst - origin) // 900)]
        native = Axis(origin, 300, (end_pst - origin) // 300 + 1)
        got = result(w, native, published, strict=True)
        assert got["native_and_published"]["status"] == "complete"
        assert got["native_and_published"]["missing_tail_s"] == 0


def test_per_source_forcing_provenance_distinguishes_supplied_from_held_repeated_and_extended():
    from fdmr_runner.forecast import extend, extend_provenance, repeat_last_day, repeat_last_day_provenance
    from fdmr_runner.forecast_coverage import assess_forcing

    # 6 future 15-min targets after i_now=1: forecast supplies step 2, misses step 3 (gap), supplies step 4, then ends
    measured = [10.0, 12.0]
    fc = [None, 11.0, 14.0, None, 18.0, None, None, None]
    vals, last = extend(measured, fc, i_now=1, n=8, blend_steps=2)
    assert last == 4 and all(v is not None for v in vals)
    labels = extend_provenance(measured, fc, i_now=1, n=8)
    assert labels == [
        "supplied_measured", "supplied_measured",
        "supplied_forecast", "held_gap", "supplied_forecast",
        "held_tail", "held_tail", "held_tail",
    ]
    wx_labels = repeat_last_day_provenance(labels, last=4, per_day=2)
    assert len(repeat_last_day(vals, 4, 2)) == 8
    assert wx_labels[5:] == ["repeated", "repeated", "repeated"]

    w = Window(ORIGIN, 6 * 900, 900)
    targets = list(w.targets())
    rep = assess_forcing(w, {
        "river": dict(zip(targets, labels[2:], strict=True)),
        "weather": dict(zip(targets, wx_labels[2:], strict=True)),
        "bay_mesh": {t: ("supplied_forecast" if i < 2 else "extended") for i, t in enumerate(targets)},
    })
    assert rep["forcing_status"] == "extended_or_held"
    assert rep["sources"]["river"]["continuous_supplied_horizon_s"] == 900
    assert rep["sources"]["river"]["counts_by_policy"] == {"supplied_forecast": 2, "held_gap": 1, "held_tail": 3}
    assert rep["sources"]["weather"]["counts_by_policy"]["repeated"] == 3
    assert rep["sources"]["bay_mesh"]["continuous_supplied_horizon_s"] == 1800
    assert rep["sources"]["bay_mesh"]["segments"][-1]["policy"] == "extended"


@pytest.mark.parametrize("day", ["2026-03-08", "2026-11-01", "2026-12-31", "2028-02-29"])
def test_fixed_pst_midnight_matches_the_dss_clock_and_covers_each_last_hour(day):
    from fdmr_plugins.dsm2 import dss
    from fdmr_runner.forecast_coverage import pst_coupled_end, pst_end_after

    pst = timezone(timedelta(hours=-8))
    midnight = datetime.fromisoformat(day).replace(tzinfo=timezone.utc)
    for n in range(96):
        origin = int((midnight + timedelta(minutes=15*n)).timestamp())
        target = origin + 14*DAY
        exact = pst_end_after(target)
        assert target < exact <= target + DAY
        assert datetime.fromtimestamp(exact, pst).time() == time(0)
        assert dss.label(exact)[1] == "2400"
        assert dss.label(exact-900)[1] == "2345"
        assert dss.label(exact+900)[1] == "0015"

        # The scheduled 06:20 and 18:20 launches are five minutes into
        # a quarter. An hourly ocean file must bracket the final fraction.
        end = pst_coupled_end(origin + 300, 14*DAY)
        assert end == pst_coupled_end(origin, 14*DAY)
        assert datetime.fromtimestamp(end, timezone.utc).time() == time(8)
        assert end - 3600 >= target
        assert end - DAY - 3600 < target
        assert (end - 900) >= target


def test_midnight_and_fractional_last_hour_need_the_next_pst_day():
    from fdmr_runner.forecast_coverage import pst_coupled_end, pst_end_after

    t = int(datetime(2026, 12, 31, 8, tzinfo=timezone.utc).timestamp())
    assert pst_end_after(t-1) == t
    assert pst_end_after(t) == t+DAY
    assert pst_coupled_end(t-3600, 0) == t
    assert pst_coupled_end(t-2700, 0) == t+DAY
    with pytest.raises(ValueError):
        pst_coupled_end(t, -1)
