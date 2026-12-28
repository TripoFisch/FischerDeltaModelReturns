"""Checks for a two-gauge wave arriving after the measurement cutoff."""
import numpy as np
import pytest

from fdmr_plugins.river_routing.incoming import incoming_wave


def example(q=(8., 6., 7., 9., 11.), t=(0., 1., 2., 3., 4.),
            targets=(3., 3.5, 4., 5., 6.), cutoff=3., lag=1.5, gap=1.,
            local=(10., 8.), times=(3., 4.)):
    return incoming_wave(t, q, times, local, targets, cutoff_s=cutoff,
                         lag_s=lag, max_gap_s=gap)


def test_fractional_transit_and_cutoff():
    np.testing.assert_allclose(example(), [10., 10.5, 11.5, 12.5, 12.5])
    np.testing.assert_array_equal(example(lag=0), np.full(5, 10.))
    np.testing.assert_array_equal(example(lag=1.), [10., 11., 12., 12., 12.])
    np.testing.assert_array_equal(example(targets=[30., 60.]), [12.5, 12.5])
    np.testing.assert_array_equal(example(q=(8., 6., 7., 9., -1e6), local=(10., 1e7)), example())


def test_missing_support_stays_missing():
    assert np.isnan(example(t=[0., 1., 2., 3.5, 4.])).all()
    assert np.isnan(example(times=[1., 4.])).all()
    assert np.isnan(example(gap=0.5)).all()
    assert np.isnan(example(q=[8., 6., np.nan, 9., 11.])).all()
    assert np.isnan(example(q=[], t=[])).all()
    # No crossing a two-second data gap to interpolate a missing middle point.
    np.testing.assert_allclose(example(q=[7., 6., 9., 11.], t=[0., 1., 3., 4.], lag=2.),
                               [10., np.nan, np.nan, 13., 13.], equal_nan=True)
    assert np.isnan(example(q=[20., 20., 18., 0., 11.])[-1])


@pytest.mark.parametrize("arg", [dict(lag=-1.), dict(targets=[2.]), dict(t=[0, 1, 1, 3, 4]),
                                 dict(cutoff=np.nan), dict(targets=[np.inf]), dict(q=[7.]),
                                 dict(q=[8., -1., 7., 9., 11.]), dict(times=[3., 2.]), dict(gap=0.)])
def test_invalid_inputs(arg):
    with pytest.raises(ValueError):
        example(**arg)


@pytest.mark.parametrize("step,ratio", [(300., 8.25), (900., 10.75), (1800., 12.125)])
@pytest.mark.parametrize("sign", [-1., 1.])
def test_complete_flow_pulse(step, ratio, sign):
    t = step*np.arange(-14., 1.)
    lag = step*ratio
    q = np.full_like(t, 40.)
    q[-6:-3] += sign*np.array([2., 4., 2.])
    knots = np.r_[0., (t+lag)[t+lag > 0], lag+step]
    result = incoming_wave(t, q, [0.], [35.], knots, cutoff_s=0., lag_s=lag, max_gap_s=step)
    volume = np.sum(np.diff(knots)*((result[1:]-35.)+(result[:-1]-35.))/2)
    assert volume == pytest.approx(sign*8*step, rel=1e-9)
    assert result[0] == result[-1] == 35.
