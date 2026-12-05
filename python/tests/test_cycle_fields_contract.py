"""Published series preserve exact samples, missing support and station identity."""
import sys
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_runner import cycle_fields


def test_exact_sample_before_a_gap_remains_observed_without_bridging_the_gap():
    values = np.array([[1., 10.], [3., np.nan], [np.nan, 30.], [7., 40.]])
    times = np.array([-1, 0, 5, 10, 15, 20, 25, 30, 31]) + 1000
    result = cycle_fields.at_times(1000, 10, values, times)
    np.testing.assert_allclose(result, [[np.nan, np.nan], [1., 10.], [2., np.nan],
                                       [3., np.nan], [np.nan, np.nan], [np.nan, 30.],
                                       [np.nan, 35.], [7., 40.], [np.nan, np.nan]],
                               equal_nan=True)


def test_integer_input_still_interpolates_fractional_values():
    np.testing.assert_equal(cycle_fields.at_times(0, 10, np.array([[1], [4]]), np.array([5])), [[2.5]])


@pytest.mark.parametrize("step", [0, -10])
def test_invalid_interpolation_step_is_rejected(step):
    with pytest.raises(ValueError, match="positive"):
        cycle_fields.at_times(0, step, np.array([[1.]]), np.array([0]))


def install_reader(tmp_path, monkeypatch, records):
    reach = tmp_path / "r"
    reach.mkdir()
    for name in records:
        (reach / f"{name}.fdf").touch()

    def read(path):
        from pathlib import Path

        n, steps, t0, step, fields = records[Path(path).stem]
        return "r", 1, n, 1, steps, t0, step, fields

    monkeypatch.setitem(sys.modules, "fdmr_py", SimpleNamespace(read_field_file=read))


def test_station_selection_keeps_order_duplicates_missing_days_and_fields(tmp_path, monkeypatch):
    install_reader(tmp_path, monkeypatch, {
        "a": (3, 2, 100, 10, [("level", "m", [1, 2, 3, 4, 5, 6])]),
        "c": (3, 2, 140, 10, [("level", "m", [7, 8, 9, 10, 11, 12]),
                              ("flow", "m3/s", [13, 14, 15, 16, 17, 18])]),
    })
    t0, step, fields = cycle_fields.read_days(tmp_path, "r", ["c", "missing", "a"],
                                            ["level", "flow"], columns=[2, 0, 2], dtype=np.float32)
    assert (t0, step) == (100, 10)
    assert fields["level"].dtype == np.float32
    np.testing.assert_equal(fields["level"], [[3, 1, 3], [6, 4, 6], [np.nan] * 3, [np.nan] * 3,
                                             [9, 7, 9], [12, 10, 12]])
    assert np.isnan(fields["flow"][:4]).all()
    np.testing.assert_equal(fields["flow"][4:], [[15, 13, 15], [18, 16, 18]])


@pytest.mark.parametrize("second,match", [
    ((2, 2, 125, 10, []), "not aligned"),
    ((2, 2, 120, 5, []), "different time steps"),
    ((3, 2, 120, 10, []), "column counts"),
    ((2, 2, 120, 0, []), "invalid field"),
    ((2, 2, 120, -10, []), "invalid field"),
])
def test_incompatible_days_are_rejected_before_combining_station_columns(tmp_path, monkeypatch, second, match):
    install_reader(tmp_path, monkeypatch, {"a": (2, 2, 100, 10, []), "b": second})
    with pytest.raises(ValueError, match=match):
        cycle_fields.read_days(tmp_path, "r", ["a", "b"], ["level"], columns=[0])
