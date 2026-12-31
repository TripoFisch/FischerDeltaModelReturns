import numpy as np
import pytest
from relax_widths import duration, recent, widths


def test_no_fill_or_scale_when_sparse():
    h = np.ones(200)
    assert duration(h) == 1 and recent(h) == 1
    h[::2] = np.nan
    assert duration(h) == 0
    assert recent(h) == 1


def test_known_changes():
    h = np.arange(400, dtype=float)
    assert recent(h) == 1
    assert duration(h) == 116
    h[:51] = 3 * h[:51] - 100
    assert recent(h) > 1
    h[:51] = np.nan
    assert recent(h) == 1


def test_limits():
    assert widths(1, 2, 3, 1, 3) == [2, 1, 1.5]
    assert widths(1, 2, 1e6, 3, 12)[0] == 2
    assert widths(1, 2, 1e6, 3, 12)[2] == pytest.approx(1, abs=2e-5)
    with pytest.raises(ValueError):
        widths(1, 2, 1, 1, 0)
