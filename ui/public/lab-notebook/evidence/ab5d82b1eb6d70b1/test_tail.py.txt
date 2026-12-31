from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_quality_tail_20261231 import tail  # noqa: E402


def test_continuous_join_and_no_amplification():
    t = np.arange(26.)
    a = 0.23 * t + 4 * np.cos(2*np.pi*t/12.4206)
    b = tail.extend(a, np.arange(336))
    assert np.allclose(b[0], a[-1])
    assert b.min() >= a.min()-1e-12 and b.max() <= a.max()+1e-12
    assert np.allclose(tail.extend(t*0+6, np.arange(336)), 6)


def test_period_and_mean():
    a = np.arange(26.)
    b = tail.extend(a, [24., 24.8412, 48., 49.6824])
    assert np.allclose(b[:, 0], a[1:].mean())
    assert np.allclose(b[[0, 2], 1], a[-1])
    assert np.allclose(b[[1, 3], 2], a[-1])
