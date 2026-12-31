import numpy as np
from recession import drain, extend


def test_analytical_limits():
    for power in (False, True):
        days = np.array([0., 1.e-6, 1.e6])
        y = drain(20., 10., .4, days, power)
        assert y[0] == 20. and abs(y[-1]-10.) < 1.e-8
        assert abs((y[1]-y[0])/1.e-6 + 4.) < 1.e-5
        np.testing.assert_allclose(drain(20., 10., 0., days, power), 20.)


def test_rising_flat_and_falling():
    for seq in (np.arange(230.), np.ones(230), np.zeros(230)):
        assert all(np.all(y==seq[-1]) for y in extend(seq, 1., 20).values())
    q = np.exp(-np.arange(200)/60.)
    y = extend(q, q[-1]/2, 48)
    np.testing.assert_allclose(y["linear"], q[-1]*np.exp(-np.arange(1,49)/60))
    assert np.all(y["base"] > y["power"])
    assert np.all(y["power"] > y["linear"])
