import numpy as np
import pytest
from parcel_memory import memory, predict


def test_constant():
    for x in (0.0, 4.0, 1e-14):
        for v in memory(np.full(144, x), -2).values():
            np.testing.assert_allclose(v, 1.0)


def test_reversible():
    wave = np.repeat([4.0, 2.0, 4.0], 100)
    w = memory(wave, 2.0)
    assert w["returning"][-1] == w["dilution"][-1] == 1.0
    assert w["travel"][-1] == pytest.approx(np.exp(-2.0))
    assert w["returning"][149] == pytest.approx(np.exp(-1.0))
    assert w["dilution"][149] == 0.5
    assert np.all(np.diff(w["travel"]) <= 0)


def test_no_ratio():
    for x, off in [
        (np.repeat([0.0, 4.0], 100), 3.0),
        (np.repeat([3.0, 0.0], 100), 0.0),
    ]:
        w = memory(x, off)
        np.testing.assert_equal(w["dilution"], np.ones_like(x))


def test_alignment():
    x = np.arange(200.0)
    w = memory(x, -100.0)
    assert w["travel"][49] == 1 and w["travel"][50] < 1.0
    np.testing.assert_allclose(w["travel"][149:], np.exp(-1.0))
    np.testing.assert_allclose(w["dilution"], 1.0)


def test_decreasing():
    wave = np.repeat([4.0, 2.0], 100)[:, None]
    decay = np.full_like(wave, 0.5)
    alt, _ = predict(
        None, wave, np.array([2.0]), np.array([True]), np.full_like(wave, 2.25), decay
    )
    assert alt["dilution"][-1, 0] == 2 + 0.5 * (1.0 + 0.25)
    alt, _ = predict(
        None, wave, np.array([-2.0]), np.array([False]), np.full_like(wave, -2.0), decay
    )
    for v in alt.values():
        np.testing.assert_equal(v, wave - 1.0)


@pytest.mark.parametrize(
    "x", [np.ones(99), -np.ones(100), np.full(100, np.nan), np.ones((100, 2))]
)
def test_invalid(x):
    with pytest.raises(ValueError):
        memory(x, 1.0)
