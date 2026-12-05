import importlib.util
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import box

HERE = (
    Path(__file__).resolve().parents[2]
    / "tools/validation/sacramento_connected_storage"
)


def load(name):
    spec = importlib.util.spec_from_file_location(
        "connected_test_" + name, HERE / (name + ".py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


m = load("model")
g = load("geometry")


def test_spatial_partition_is_independent_and_closes():
    areas, parts = g.partition(
        box(0, 0, 100, 100), {"west": [25, 50], "east": [75, 50]}
    )
    assert areas == pytest.approx({"west": 5000.0, "east": 5000.0})
    assert parts["west"].intersection(parts["east"]).area == 0


def test_missing_or_impossible_area_not_silently_filled():
    for area, delta, fraction in [
        (np.nan, 1.0, 0.5),
        (100.0, np.nan, 0.5),
        (-1.0, 1.0, 0.5),
        (1.0, 1.0, 1.01),
    ]:
        with pytest.raises(ValueError):
            m.storage_change(area, delta, fraction)


def test_storage_release_sign_and_exterior_cancellation():
    base = {
        "median": {
            "unresolved_residual_m3": {
                "wilkins_verona": -100.0,
                "verona_freeport": 20.0,
            }
        }
    }
    row = m.scenarios(100.0, -0.5, [1.0], base, 10.0)[0]
    assert row["storage_change_m3"] == -50.0
    assert row["mainstem_cases"]["median"]["upper_residual_m3"] == -50.0
    assert row["mainstem_cases"]["median"]["whole_residual_m3"] == -30.0


def test_opposing_stages_remain_observable_with_unknown_offsets():
    intervals = np.array([[0.0, 1.0], [1.0, 2.0]])
    a = np.array([[3.0, 2.0], [2.0, 1.0]])
    b = np.array([[5.0, 6.0], [6.0, 7.0]])
    result = m.coherence(intervals, a, b)
    shifted = m.coherence(intervals, a + 100, b - 40)
    assert result == shifted
    assert result["cumulative_change_difference_m"] == -4.0
    assert result["same_direction_fraction_all"] == 0.0


def test_gaps_are_not_treated_as_observed_change():
    intervals = np.array([[0.0, 1.0], [3.0, 4.0]])
    a = np.array([[0.0, 1.0], [10.0, 11.0]])
    result = m.coherence(intervals, a, a)
    assert result["signed_stage_change_a_m"] == 2.0
    assert result["covered_hours"] == pytest.approx(2 / 3600)


def test_overlapping_support_rejected():
    with pytest.raises(ValueError):
        m.coherence(
            [[0.0, 2.0], [1.0, 3.0]], [[1.0, 2.0], [2.0, 3.0]], [[1.0, 2.0], [2.0, 3.0]]
        )
