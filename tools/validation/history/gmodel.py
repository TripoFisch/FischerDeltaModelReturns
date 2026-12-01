"""DWR's G-model of Martinez's EC (#170), as DWR's DSM2 planning studies make
the EC at their Martinez boundary when no measured record exists: from the
net Delta outflow, through the "antecedent outflow" g that remembers past
outflow, and the tide at Martinez over the 21 hours before
(ref:dwr2001gmodel: DWR's dsm2_scripts/ec_boundary.py, ECEst and gCalc, with
the coefficients of planning_ec_mtz.py). Used by prepare_1977.py to give
1977's replay its Martinez EC; checked there against EMP's grab samples at D6.
"""

from __future__ import annotations

import numpy as np

# Ocean and river EC (uS/cm), the antecedent-outflow time scale, the outflow
# exponent, the coefficients of g and of the tide at 3, 6, ... 21 hours before,
# the filling term and the floor: DWR's planning_ec_mtz.py.
SO, SB = 37196.0, 2328.1
BETA = 420.5205
NPOW = 0.7750588
C = (-6.00e-05, 7.30e-05, -1.00e-05, -3.00e-05, 1.70e-06, -1.00e-04, 4.50e-05, -1.00e-04)
FILL = 53411.1  # cfs per (ft of the tide's filtered RMS a day): the Bay filling and draining
FLOOR = 200.0


def antecedent_outflow(ndo: np.ndarray, beta: float = BETA, dt_h: float = 0.25, g0: float | None = None) -> np.ndarray:
    """The antecedent outflow g (cfs) from 15-minute net outflow (cfs),
    integrated by the trapezoidal rule as DWR's gCalc."""
    b2 = 2 * beta * 24 * 365 / dt_h
    g = np.empty(len(ndo))
    g[0] = ndo[0] if g0 is None else g0
    for i in range(1, len(ndo)):
        q0, q = ndo[i - 1], ndo[i]
        qt = q - b2
        g[i] = 0.5 * (qt + np.sqrt(qt * qt + 4 * g[i - 1] * (q0 - g[i - 1] + b2)))
    return g


def g_model(ndo: np.ndarray, stage_ngvd_ft: np.ndarray, rms_filtered: np.ndarray, g0: float | None = None) -> np.ndarray:
    """Martinez's EC (uS/cm) every 15 minutes, as DWR's ECEst: `ndo`, the net
    Delta outflow (cfs) every 15 minutes; `stage_ngvd_ft`, Martinez's tide (ft
    NGVD29) every 15 minutes from 21 hours before `ndo`'s first value to its
    last; `rms_filtered`, Godin's filter of |stage| on `ndo`'s steps, whose
    daily change stands for the Bay filling and draining."""
    n = len(ndo)
    if len(stage_ngvd_ft) < n + 84:
        raise ValueError("the tide must start 21 hours before the outflow and run to its end")
    d_rms = np.concatenate([[0.0], np.diff(rms_filtered)]) * 96.0
    g = antecedent_outflow(ndo - FILL * d_rms, g0=g0)
    z = np.asarray(stage_ngvd_ft, dtype=float)
    i = np.arange(n)
    lag = sum(C[k + 1] * z[i + 72 - 12 * k] for k in range(7))
    frac = g * C[0] + 1.1 * g ** NPOW * lag
    return np.maximum(FLOOR, np.exp(frac) * (SO - SB) + SB)
