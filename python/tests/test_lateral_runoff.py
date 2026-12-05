"""Independent analytic checks for basin rain and event-volume accounting."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("ncc_loss_test", ROOT / "tools/validation/lateral_runoff/model.py")
loss = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(loss)
SPEC2 = importlib.util.spec_from_file_location("ncc_geometry_test", ROOT / "tools/validation/lateral_runoff/geometry.py")
geometry = importlib.util.module_from_spec(SPEC2)
SPEC2.loader.exec_module(geometry)
SPEC3 = importlib.util.spec_from_file_location("ncc_clock_test", ROOT / "tools/validation/lateral_runoff/clocks.py")
clocks = importlib.util.module_from_spec(SPEC3)
SPEC3.loader.exec_module(clocks)


def test_partial_hour_initial_fill_exact_and_subdivision_invariant():
    # 10 mm/hour fills 5 mm in half an hour; 2 mm/h loss then takes 1 mm.
    coarse = loss.event_losses([[10.]], 1, [5.], [2.], [.2])
    fine = loss.event_losses([[5.], [5.]], .5, [5.], [2.], [.2])
    assert coarse["excess_mm"][0, 0] == pytest.approx(5.2)
    for key in ("excess_mm", "initial_loss_mm", "constant_loss_mm"):
        assert coarse[key].sum() == pytest.approx(fine[key].sum())
    assert coarse["maximum_water_balance_error_mm"] < 1e-12


def test_intensity_matters_even_when_daily_volume_is_same():
    hourly = np.zeros((24, 1))
    hourly[0] = 24
    storm = loss.event_losses(hourly, 1, [0.], [2.], [0.])
    spread = loss.event_losses(np.ones((24, 1)), 1, [0.], [2.], [0.])
    assert storm["excess_mm"].sum() == 22
    assert spread["excess_mm"].sum() == 0


def test_dry_hours_do_not_recover_event_initial_loss_or_create_water():
    answer = loss.event_losses([[3.], [0.], [3.]], 1, [5.], [1.], [0.])
    assert answer["initial_loss_mm"].sum() == 5
    assert answer["remaining_initial_deficit_mm"].item() == 0
    assert answer["maximum_water_balance_error_mm"] < 1e-12


def test_invalid_rain_is_not_zero_and_impervious_area_is_explicit():
    with pytest.raises(ValueError):
        loss.event_losses([[np.nan]], 1, [0], [1], [0])
    with pytest.raises(ValueError):
        loss.event_losses([[2]], 1, [0], [1], [1.1])
    answer = loss.event_losses([[2]], 1, [100], [100], [1])
    assert answer["excess_mm"].item() == 2


def test_daily_boundaries_are_allocation_bounds_not_uniform_truth():
    answer = loss.daily_allocation_bounds([86400, 172800, 259200], [24, 48, 72], 43200, 216000)
    assert answer == {"minimum_m3": 48., "maximum_m3": 144., "uniform_within_day_m3": 96., "partial_days": 2}
    assert loss.daily_allocation_bounds([86400, 259200], [24, 72], 43200, 216000) is None
    assert loss.daily_allocation_bounds([86400, 172800], [24, np.nan], 0, 172800) is None
    assert loss.daily_allocation_bounds([86400, 86400], [24, 24], 0, 172800) is None


def test_polygon_hole_and_partial_cells_conserve_area():
    from shapely.geometry import Polygon
    basin = Polygon([(0, 0), (2, 0), (2, 2), (0, 2)], holes=[[(.5, .5), (1.5, .5), (1.5, 1.5), (.5, 1.5)]])
    ix, w = geometry.weights([basin], [.5, 1.5], [1.5, .5], 3310, 3310, 2)
    assert len(ix) == 4
    assert w.sum() == pytest.approx(3)
    answer = geometry.aggregate([10., 10., 10., 10.], w, .999999)
    assert answer["mm"] == [10.]
    assert answer["known_rain_volume_m3"] == pytest.approx(.03)


def test_missing_spatial_rain_never_becomes_whole_area_rain():
    result = geometry.aggregate([10., np.nan], np.array([[1., 1.]]), .999999)
    assert result["mm"] == [None]
    assert result["valid_area_fraction"] == [.5]
    assert result["known_rain_volume_m3"] == .01


def test_pervious_full_event_water_identity():
    rain = np.random.default_rng(42).uniform(0, 9, (50, 3))
    result = loss.event_losses(rain, 1, [0, 4, 20], [0, 2, 10], [0, .2, 1])
    np.testing.assert_allclose(rain, result["excess_mm"] + result["initial_loss_mm"] + result["constant_loss_mm"], atol=1e-13)


def test_stage_iv_latest_and_revised_scalar_dates_keep_same_actual_endpoint():
    end = 1796299200  # 2026-12-03T12:00:00Z
    for scalar in (end - 43200, 1796289657):
        answer = clocks.stage_clock("20261203T12:00:00", scalar, "seconds since 1970-01-01", end)
        assert answer["accumulation_end_utc"] == "2026-12-03T12:00:00+00:00"
    with pytest.raises(ValueError):
        clocks.stage_clock("20261203T00:00:00", end - 43200, "seconds since 1970-01-01", end)
    with pytest.raises(ValueError):
        clocks.stage_clock("20261203T12:00:00", end - 86400, "seconds since 1970-01-01", end)
    with pytest.raises(ValueError):
        clocks.stage_clock("20261203T12:00:00", end - 43200, "hours since 1970-01-01", end)
