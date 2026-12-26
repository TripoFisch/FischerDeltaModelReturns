"""Common forecast baselines, independent of the ledger and archive formats.

Both prospective capture and retrospective evaluation use the same clock,
units and sampling rules. The prospective path saves the fitted coefficients
so that later observation revisions cannot change a filed prediction.
"""

from __future__ import annotations

import numpy as np

from fdmr_plugins.turbidity import ssc_from_turbidity


DAY = 86_400
HOUR = 3600
TIDE_DAYS = 30
# M2, S2, K1, O1. A pre-origin window of at least a spring-neap cycle is needed.
TIDE_FREQUENCIES = 2 * np.pi / (HOUR * np.array([12.4206012, 12, 23.9344721, 25.8193387]))
TIDAL_REACHES = {"1d-tidal-network", "2d-field", "coastal-field"}
TIDAL_QUANTITIES = {"water_level", "discharge", "salinity", "specific_conductance"}


def harmonics(offsets: np.ndarray) -> np.ndarray:
    """Design matrix for a constant plus sine and cosine pairs at each tidal frequency."""
    phases = np.asarray(offsets).reshape(-1, 1) * TIDE_FREQUENCIES
    return np.column_stack([np.ones(len(phases)), np.cos(phases), np.sin(phases)])


def fit_tide(mt: np.ndarray, mv: np.ndarray, origin: int) -> tuple[np.ndarray, float | None] | None:
    """Fit only pre-issue observations with enough independent tidal coverage."""
    start = np.searchsorted(mt, origin - TIDE_DAYS * DAY)
    end = np.searchsorted(mt, origin, side="right")
    if end == 0:
        return None
    recent = origin - mt[end - 1] <= 6 * HOUR
    # Hold out the recent sample that will supply the residual correction.
    last = end - int(recent)
    history = mt[start:last]
    if len(history) < 100 or history[-1] - history[0] < 15 * DAY or len(np.unique(history // DAY)) < 15:
        return None
    design = harmonics(history - origin)
    coefficients, _, rank, singular = np.linalg.lstsq(design, mv[start:last], rcond=None)
    if rank != design.shape[1] or singular[-1] < singular[0] / 1e6:
        return None
    residual = mv[end - 1] - (harmonics(mt[end - 1] - origin) @ coefficients)[0] if recent else None
    return coefficients, residual


def related_values(values, relation: dict) -> np.ndarray:
    """The same check-point conversion for frozen baselines and verification."""
    return np.array([ssc_from_turbidity(v, relation["a"], relation["b"]) for v in values])


def persistence(mt: np.ndarray, mv: np.ndarray, cycle: int) -> float | None:
    """Persistence: the last reading at the cycle's time (within 6 hours), held."""
    c = int(np.searchsorted(mt, cycle, side="right")) - 1
    return float(mv[c]) if c >= 0 and cycle - int(mt[c]) <= 6 * 3600 else None
