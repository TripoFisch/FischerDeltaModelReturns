"""A provider subset must retain native positions, not just plausible bounds."""

from types import SimpleNamespace

import numpy as np
import pytest

from tools.validation.radar_gate_resolution.complete_clipped import validate


def case():
    axes = {
        "lat": np.array([37.72, 37.725, 37.73]),
        "lon": np.array([-122.59347, -122.58826, -122.58306]),
    }
    current = SimpleNamespace(
        t=np.arange(24) * 3600, lat=axes["lat"].copy(), lon=axes["lon"].copy()
    )
    return current, axes


def test_valid_native_subset_keeps_float_serialization_tolerance():
    current, axes = case()
    current.lat = current.lat.astype(np.float32).astype(float)
    current.lon = current.lon.astype(np.float32).astype(float)
    validate(current, axes, 0)


def test_misplaced_subset_origin_is_rejected_even_inside_requested_region():
    current, axes = case()
    current.lon = np.array([-122.65, -122.64479, -122.63958])
    with pytest.raises(ValueError, match="native grid"):
        validate(current, axes, 0)


def test_wrapping_bad_provider_coordinates_cannot_repair_their_positions():
    current, axes = case()
    returned = np.array([237.35, 237.35521, 237.36042])
    current.lon = (returned + 180) % 360 - 180
    with pytest.raises(ValueError, match="native grid"):
        validate(current, axes, 0)


def test_missing_hour_cannot_be_filled_by_endpoint_hold():
    current, axes = case()
    current.t = np.delete(current.t, 12)
    with pytest.raises(ValueError, match="Incomplete or shifted day"):
        validate(current, axes, 0)


def test_duplicate_native_coordinate_is_not_unique_support():
    current, axes = case()
    current.lon[1] = current.lon[0]
    with pytest.raises(ValueError, match="native grid"):
        validate(current, axes, 0)
