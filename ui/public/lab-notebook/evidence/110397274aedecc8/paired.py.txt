"""Symmetric thermometer comparison for research. Never fill or edit observations."""
from dataclasses import dataclass
import numpy as np

HOUR = 3600
LIMIT_C = 3.


@dataclass(frozen=True)
class Check:
    status: str
    constant: tuple[bool, bool] | None = None
    difference: float | None = None


def available(series, issue, *, receipt):
    """Require an explicit choice of measurement or receipt clock."""
    raw = np.asarray(series)
    if raw.ndim != 2 or raw.shape[1] < (3 if receipt else 2):
        raise ValueError("expected timestamp, degC and any required receipt")
    keep = raw[:, 0] <= issue
    if receipt:
        keep &= (raw[:, 2] >= raw[:, 0]) & (raw[:, 2] <= issue)
    data = raw[keep & (raw[:, 0] > issue - 168 * HOUR), :2]
    if not np.isfinite(data).all() or np.any(np.diff(data[:, 0]) <= 0):
        raise ValueError("require finite values and strictly increasing observation times")
    return data


def check(first, second, issue, *, receipt):
    """Compare exact pairs. A flat series alone does not identify the wrong sensor."""
    a = available(first, issue, receipt=receipt)
    b = available(second, issue, receipt=receipt)
    if not len(a) or not len(b) or a[-1, 0] != b[-1, 0] or issue - a[-1, 0] > 2 * HOUR:
        return Check("unassessed")
    t, i, j = np.intersect1d(a[:, 0], b[:, 0], assume_unique=True, return_indices=True)
    delta = a[i, 1] - b[j, 1]
    if (len(np.unique(np.ceil((t - issue) / HOUR))) < 126
            or np.median(np.abs(delta)) > LIMIT_C):
        return Check("unassessed")
    last = float(delta[-1])
    if abs(last) <= LIMIT_C:
        return Check("agree", difference=last)
    recent = t > t[-1] - 4 * HOUR
    occupied = np.unique(np.ceil((t[recent] - t[-1]) / HOUR))
    if len(occupied) < 4 or np.any(delta[recent] * np.sign(last) <= LIMIT_C):
        return Check("disagree", difference=last)
    flat = (bool(np.ptp(a[i[recent], 1]) == 0), bool(np.ptp(b[j[recent], 1]) == 0))
    return Check("sustained", flat, last)
