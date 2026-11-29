"""Conservative remapping between layer schemes (fdmr_plugins.layers, issue #122)."""

import numpy as np
import pytest

from fdmr_plugins import layers as L

THIRDS = (0.0, 1 / 3, 2 / 3, 1.0)


def integral(values, bounds):
    return (np.asarray(values) * np.diff(bounds)[:, None]).sum(axis=0)


def test_remapping_keeps_the_depth_integral_between_any_two_schemes():
    rng = np.random.default_rng(3)
    src = L.even_sigma(20)
    v = rng.uniform(0, 32, size=(20, 7))  # 20 layers at 7 places
    for dst in (THIRDS, (0.0, 0.1, 0.9, 1.0), (0.0, 0.05, 0.37, 0.41, 1.0), L.SINGLE, L.even_sigma(7)):
        out = L.remap(v, src, dst)
        assert out.shape == (len(dst) - 1, 7)
        assert np.allclose(integral(out, dst), integral(v, src))


def test_twenty_even_layers_to_thirds_is_the_overlap_weighted_mean():
    src = L.even_sigma(20)
    v = np.arange(20, dtype=float)[:, None]
    out = L.remap(v, src, THIRDS)[:, 0]
    # The top third holds layers 0-5 whole and a third of layer 6 (each layer is 0.05 thick).
    top = (sum(range(6)) * 0.05 + 6 * (1 / 3 - 0.30)) / (1 / 3)
    assert out[0] == pytest.approx(top)
    assert out.mean() == pytest.approx(v.mean())  # equal thirds: their plain mean is the depth mean


def test_one_layer_spreads_evenly_and_many_average_to_one():
    v = np.array([[12.0, 30.0]])
    spread = L.remap(v, L.SINGLE, THIRDS)
    assert np.allclose(spread, [[12.0, 30.0]] * 3)  # the well-mixed profile
    layered = np.array([[10.0], [20.0], [30.0]])
    assert L.depth_mean(layered, (0.0, 0.5, 0.75, 1.0))[0] == pytest.approx(10 * 0.5 + 20 * 0.25 + 30 * 0.25)


def test_the_same_scheme_is_left_as_it_is_and_a_finer_round_trip_returns():
    v = np.array([[1.0], [5.0], [9.0]])
    assert np.allclose(L.remap(v, THIRDS, THIRDS), v)
    # To a scheme that splits each layer and back: unchanged.
    fine = np.sort(np.concatenate([THIRDS, [1 / 6, 1 / 2, 5 / 6]]))
    assert np.allclose(L.remap(L.remap(v, THIRDS, fine), fine, THIRDS), v)


def test_amounts_split_by_thickness_keep_their_total():
    q = np.array([[30.0], [-10.0]])  # a flow out at the top and in at the bottom, m3/s per layer
    out = L.remap(q, (0.0, 0.5, 1.0), THIRDS, kind="amount")
    assert out.sum() == pytest.approx(20.0)
    assert out[:, 0] == pytest.approx([20.0, 10.0 - 10.0 / 3, -20.0 / 3])


def test_a_profile_short_of_the_bed_gives_the_mean_of_what_it_covers():
    # A measured profile in 1 m bins from 0.5 to 7.5 m, in water 10 m deep.
    bins = np.arange(0.5, 8.0, 1.0)
    v = np.linspace(20.0, 27.0, 7)[:, None]
    dst = np.array(THIRDS) * 10.0
    out = L.remap(v, bins, dst, covered_only=True)[:, 0]
    # The top third (0-3.33 m) is covered from 0.5 m: two whole bins and 0.83 m of the third.
    assert out[0] == pytest.approx(np.average(v[:3, 0], weights=[1.0, 1.0, 10 / 3 - 2.5]))
    # The bed third (6.67-10 m) holds the 6.5-7.5 m bin's part below 6.67 m alone.
    assert out[2] == pytest.approx(v[6, 0])
    # Without covered_only, schemes that span different depths are refused.
    with pytest.raises(ValueError):
        L.remap(v, bins, dst)
    # A bin with no value covers nothing.
    v2 = v.copy()
    v2[6] = np.nan
    assert np.isnan(L.remap(v2, bins, dst, covered_only=True)[2, 0])


def test_a_correction_below_zero_reduces_the_stratification_and_keeps_the_mean():
    # A column fresher on top, shifted 6 psu down: its top layer would be -4.
    shifted = np.array([[2.0, 10.0], [6.0, 14.0], [10.0, 18.0]]) - 6.0
    mean = np.maximum(L.depth_mean(shifted, THIRDS), 0.0)  # the corrected depth mean, 0 and 8
    out = L.keep_above(shifted, THIRDS, mean)
    assert np.allclose(L.depth_mean(out, THIRDS), mean)
    assert out.min() >= -1e-12
    assert np.allclose(out[:, 0], 0.0)  # a mean of zero leaves no room for any stratification
    assert np.allclose(out[:, 1], shifted[:, 1])  # a column that stays above zero is left as it is
    # Partly: mean 1, the surface 3 below it, so the departures are scaled by a third.
    col = np.array([[-2.0], [1.0], [4.0]])
    assert np.allclose(L.keep_above(col, THIRDS, np.array([1.0]))[:, 0], [0.0, 1.0, 2.0])


def test_bad_schemes_are_refused():
    with pytest.raises(ValueError):
        L.check_bounds([0.0, 0.5, 0.5, 1.0])
    with pytest.raises(ValueError):
        L.remap(np.ones((2, 1)), THIRDS, L.SINGLE)
