import numpy as np
from station_shape import shared, station, spread


def test_consensus_and_disagreement():
    a, b = np.array([2.0, 3.0, 4.0, -2.0]), np.array([-2.0, 2.0, 0.0, -5.0])
    np.testing.assert_allclose(shared(a, b), [0.0, 1.0, 0.0, -1.0])


def test_unknown_history_does_not_add_information():
    x = np.arange(1.0, 301.0)
    for n in (0, 74, 100):
        y = np.full(672, np.nan)
        if n:
            y[-n:] = np.arange(n) * 5
        for v in station(y, x, x, x).values():
            np.testing.assert_array_equal(v, x)


def test_station_shape_keeps_a_flat_predictor_flat():
    y = np.arange(672.0) % 100
    x = np.full(300, 120.0)
    for v in station(y, x, x, x).values():
        np.testing.assert_array_equal(v, x)


def test_spread_is_bounded_despite_a_large_historical_pulse():
    x = np.arange(300.0) % 100
    y = 50.0 * (np.arange(700.0) % 100)
    assert np.max(abs(spread(y, x))) < 55.0
    assert np.ptp(spread(y, x)) > 75.0
