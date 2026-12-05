"""PSS-78 conversion at the data boundary, preserving missing conductance.

The native helper's legacy contract clamps nonpositive input to fresh water
and also maps NaN to zero. A missing observation or unpublished junction is
not freshwater, so convert only finite conductance. Finite values retain
the native calculation, including its existing low-conductance behaviour.
"""
from __future__ import annotations

import numpy as np


def from_conductance(ec) -> np.ndarray:
    """Specific conductance (uS/cm, 25 C) to salinity; NaN for nonfinite input."""
    import fdmr_py

    values = np.asarray(ec, dtype=float)
    finite = np.isfinite(values)
    out = np.full(values.shape, np.nan)
    if finite.any():
        out[finite] = fdmr_py.practical_salinity(values[finite].tolist())
    return out
