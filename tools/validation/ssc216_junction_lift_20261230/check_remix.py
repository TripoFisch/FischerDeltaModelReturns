import numpy as np
import pytest
from remix import raised


def test_lift():
    mass = np.array([0.0, 10.0, 10.0, 10.0, 10.0])
    area = np.full(5, 100.0)
    volume = np.array([100.0, 100.0, 100.0, 100.0, 0.0])
    power = np.array([1.0, 0.0, 0.001, 1.0e3, 1.0])
    speed, spent, kept, nominal = raised(0.00025, mass, area, volume, power, 300.0)
    assert speed[0] == speed[1] == speed[4] == 0.00025
    assert 0.00025 > speed[2] > 0
    assert speed[3] == 0
    assert kept[3] == nominal[3]
    assert not np.any(spent > power * 300 + 1.0e-11)
    hard = raised(0.00025, mass, area, volume, power, 300.0, True)
    assert hard[2][2] > kept[2]
    np.testing.assert_allclose(hard[1][2], power[2] * 300.0)


def test_reject_negative():
    a = np.ones(1)
    with pytest.raises(ValueError):
        raised(0.00025, a, a, a, -a, 300.0)


def test_step_before_driver_constructor_patch():
    from unittest.mock import patch

    import replay
    from remix import BASE_STEP

    original = replay.Intervention.step
    with patch.object(replay, "Intervention", lambda *args: args):
        assert BASE_STEP is original
