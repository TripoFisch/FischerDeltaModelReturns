import numpy as np
import pytest
from mixing_work import additional_stress, footprint


def test_quiet_and_power_cap():
    shear = np.array([2.0, 0.0, 1.0, 1.0])
    volume = np.array([50.0, 50.0, 0.0, 0.02])
    watts = np.array([100.0, 100.0, 0.0, 1.0e6])
    y = additional_stress(shear, volume, watts)
    np.testing.assert_allclose(y, [2 * (1 - np.exp(-1)), 0.0, 0.0, 1.0])
    assert np.all(y * volume <= watts)
    with pytest.raises(ValueError):
        additional_stress(shear, -volume, watts)


def test_opposing_outlets():
    heads = np.array([0, 0, 3])
    tails = np.array([2, 2, 3])
    end = np.array([0, 1, 1])
    supply = np.array([3.0, 4.0, 7.0])
    np.testing.assert_allclose(footprint(supply, heads, tails, end, 4, 1), [3, 0, 4, 7])
    np.testing.assert_allclose(
        footprint(supply, heads, tails, end, 4, 2), [1.5, 3.5, 2, 7]
    )


def test_low_power():
    t = np.ones(4)
    small = np.full(4, 1.0e-10)
    np.testing.assert_allclose(additional_stress(t, t, small), small, atol=1.0e-19)
