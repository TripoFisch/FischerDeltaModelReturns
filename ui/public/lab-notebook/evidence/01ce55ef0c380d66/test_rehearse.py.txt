import numpy as np
import pytest
from rehearse import H, bounded, combine, reconstruct, rehearsal


def test_block_gain_and_shape_only():
    assert bounded(np.array([0.0, 1.0, -5.0]), np.array([1.0, 4.0, 1.0])) == 0.25
    h = np.arange(60)
    x = np.full(60, 10.0)
    z = np.full(60, 14.0)
    few = [{"amount": 0.25, "shape_only": 0.0, "mae_model": 1.0, "mae_tide": 2.0}]
    assert combine(h, x, z, few)[1] is None
    curves, g = combine(h, x, z, few * 2)
    assert g["switch"] == 0 and curves["switch"][10] == 10
    assert curves["amount"][1] == 11 and curves["amount"][50] == 14
    assert np.array_equal(z, curves["shape_only"])


def test_later_readings_do_not_enter_fit():
    ts = np.arange(-28 * 24, 26) * H
    x = 100 + np.sin(ts / H)
    when = np.arange(1, 26) * H
    z = reconstruct(ts, x, 0, 6 * H, when)
    assert z is not None
    x[ts > -6 * H] = 5.0e4
    np.testing.assert_array_equal(z, reconstruct(ts, x, 0, 6 * H, when))
    with pytest.raises(ValueError):
        rehearsal(ts, x, 0, [])


def test_sample_partition():
    ts = np.arange(-28 * 24, 1) * H
    x = 100 + np.sin(ts / H)
    rows = [(t, 0.0, 1.0, 0.0, True) for t in ts[-75:]]
    checks = rehearsal(ts, x, 6 * H, rows)
    assert len(checks) == 3 and sum(d["n"] for d in checks) == 75
    assert not rehearsal(ts, x, 6 * H, rows[-11:])
