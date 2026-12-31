from collections import Counter

import numpy as np
import pytest

from routing import eligible, route


@pytest.mark.parametrize("steps", [1,2])
def test_impulse_volume_with_change_in_storage(steps):
    pulse = np.zeros(240)
    pulse[10] = 100.
    outbound, error = route(pulse,steps)
    assert abs(error) < 1e-6 and np.all(outbound >= 0.)
    assert abs(sum(outbound)-100.) < 1e-9 and np.all(outbound[:10] == 0.)


def test_complete_windows_and_separation():
    rise = np.zeros(390)
    rise[60:65] = 40.
    rise[125:130] = 40.
    rise[270:275] = 40.
    down = np.zeros_like(rise)
    assert list(eligible(rise, down, Counter())) == [60,270]
    down[271] = np.nan
    assert list(eligible(rise, down, Counter())) == [60]
