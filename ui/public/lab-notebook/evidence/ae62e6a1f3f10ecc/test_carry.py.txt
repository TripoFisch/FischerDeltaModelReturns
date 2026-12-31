import numpy as np
import pytest
from carry import learn, retained, transfer


def test_need_two_halves_and_limit():
    x = np.ones(12)
    assert retained(x, x * 2) == 1
    assert retained(x, x * 0.5, True) == pytest.approx(0.5)
    assert retained(x, np.r_[x[:6], -x[6:]]) == 0
    assert retained(x[:11], x[:11]) == 0
    assert retained(np.zeros(12), x, True) == 0


def test_common_and_clock():
    assert transfer([4, 0, 0, 2], [0.5, 0.5, 0, 0]) == [2, 1, 0, 0, 1]
    assert transfer([4, 0, 0, -2], [0.5, 0.5, 0, 0])[-1] == 0
    assert learn(np.arange(500, dtype=float))[1] == 19
    assert learn(np.zeros(800))[0] == [0] * 4
