import numpy as np
from south_signal import common, fit, future, learn


def test_fixed_response_and_reversal():
    rng = np.random.default_rng(1802)
    q = {i: float(rng.normal()) for i in range(-27, 16)}
    c = {i: 1 - 3 * q[i - 3] for i in range(-24, 1)}
    result = fit(q, c, 3)
    assert result[1] == 3 and np.isclose(result[2], -3)
    pred, diag = learn(q, c, 14)
    assert diag["lag"] == 3
    assert np.isclose(pred[0][-1], -3 * (q[11] - q[-3]))
    assert fit({k: 1.0 for k in q}, c, 3) is None
    np.testing.assert_array_equal(
        common(np.array([1.0, -3.0, 4.0]), np.array([2.0, -2.0, -7.0])),
        [1.0, -2.0, 0.0],
    )


def test_no_invented_support():
    assert future(np.arange(400), np.zeros(400), 14) is None
    assert future(np.arange(300), np.ones(300), 14) is None
    assert future(np.arange(337), np.ones(337), 14) == dict.fromkeys(range(1, 15), 0.0)
    assert fit({i: i for i in range(-9, 1)}, {i: i for i in range(-9, 1)}, 1) is None


def test_analogs_cannot_see_later_values():
    q = {k: k * 0.01 for k in range(-24, 15)}
    c = {k: k * 0.02 + 3 for k in range(-24, 1)}
    first, _ = learn(q, c, 14)
    changed, _ = learn(q | {13: 1.0, 14: 2.0}, c, 14)
    for a, b in zip(first, changed, strict=True):
        np.testing.assert_array_equal(a[:13], b[:13])
