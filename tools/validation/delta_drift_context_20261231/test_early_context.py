import numpy as np
import pytest
from early_context import H, early, lasting, recent, signed_limit


def test_keep_earlier_forecast_with_evidence_only():
    offers = [
        (0, H, 2 * H, 1, "old"),
        (H, 2 * H - 1, 2 * H, 2, "new"),
        (H, 2 * H, 2 * H, 5, "late"),
        (0, 0, 30 * H, 9, "long"),
        (0, H, H + 1, 5, "shift"),
        (28 * H, 29 * H, 31 * H, 7, "future"),
    ]
    stamps, errors, versions = recent(
        offers, {H + 1: 7, 2 * H: 10, 30 * H: 9, 31 * H: 8}, 30 * H
    )
    assert stamps.tolist() == [2 * H] and errors.tolist() == [8] and versions == ["new"]


def test_signed_change_requires_previous_direction():
    assert signed_limit(np.array([-6.0, 2.0, -3.0]), -4).tolist() == [-4.0, 0.0, -3.0]


def test_no_new_data_and_complete_return():
    ts = np.arange(-60, 1) * H
    targets = np.arange(96) * H
    a = np.ones(96) * 200
    b = a + 10
    errors = np.full(len(ts), -3.0)
    curves, used, n = early(0, targets, a, b, ts, errors)
    assert used and n > 0
    np.testing.assert_array_equal(curves["signed"][:26], 200.0)
    np.testing.assert_array_equal(curves["magnitude"][:26], 203.0)
    for v in curves.values():
        np.testing.assert_array_equal(v[50:], b[50:])
    with pytest.raises(ValueError):
        early(0, targets, a, b, ts + 1, errors)
    assert not early(0, targets, a, b, ts[-12:], errors[-12:])[1]
    assert not early(0, targets, a, b, ts[-11:], errors[-11:])[1]


def test_final_reversal_and_monotone_trajectory():
    h = np.arange(120)
    model = 100 - np.abs(50 - h)
    combined = np.full(120, 40.0)
    joint = np.full(120, 41.0)
    restored = lasting(h, model, combined, joint)
    assert np.all(restored[20:80] == 40.0)
    assert model[-1] < model[0] and restored[-1] == 41.0
    assert np.all(lasting(h, h, combined, joint)[1:] == 41.0)
