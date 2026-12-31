from pathlib import Path
import sys
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.tidal_boundary_fortnight_20261231 import tides


def test_origin_and_recovery():
    t = np.arange(-15*tides.DAY, 1, tides.HR)
    z = np.arange(tides.HR, 14*tides.DAY+1, tides.HR)
    b = np.arange(13)/20
    v = tides.basis(t, True) @ b
    x = tides.forecasts(t, v, 0, z, None)
    np.testing.assert_allclose(x["shallow"], tides.basis(z, True) @ b, atol=1e-12)
    with pytest.raises(ValueError):
        tides.fit(t+1, v, 0, z, True)
    assert tides.forecasts(t[:-10], v[:-10], 0, z, None) is None
    assert tides.forecasts(t[-100:], v[-100:], 0, z, None) is None


def test_datum_shift_and_missing_coverage():
    t = np.arange(-15*tides.DAY, 1, tides.HR)
    z = np.arange(tides.HR, 14*tides.DAY+1, tides.HR)
    a = np.r_[t,z]
    y = np.sin(a/7000)
    ref = y[:len(t)]+3
    result = tides.forecasts(t,ref,0,z,(a,y))
    np.testing.assert_allclose(result["astronomy"], y[len(t):]+3)
    assert tides.forecasts(t,ref,0,z,(a[:-5],y[:-5])) is None
