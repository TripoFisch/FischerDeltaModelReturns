"""Flag a repeated jump using pre-issue water temperatures only."""

import numpy as np

H = 3600


def plateau(series, t, *, count=6, jump=2.0, gap=2):
    """Return the clean prefix of recent hourly observations if the tail stalls.

    Require spacing, an abrupt unsupported jump, independent prior history
    and an unchanged trailing value. Do not alter archived measurements.
    """
    a = np.asarray(series)
    past = a[(a[:, 0] <= t) & (a[:, 0] > t - 168 * H), :2]
    if len(past) < 96 + count or t - past[-1, 0] > 2 * H:
        return None
    assert np.all(np.diff(past[:, 0]) > 0) and np.isfinite(past).all()
    j = len(past) - 1
    while j > 0 and past[j, 0] - past[j - 1, 0] == H and past[j, 1] == past[j - 1, 1]:
        j -= 1
    if len(past) - j < count or j < 96 or past[j, 0] - past[j - 1, 0] > gap * H:
        return None
    before = past[:j]
    changes = np.diff(before[:, 1])[np.diff(before[:, 0]) == H]
    if len(changes) < 48:
        return None
    scale = max(0.1, 1.4826 * np.median(abs(changes - np.median(changes))))
    if abs(past[j, 1] - past[j - 1, 1]) <= max(jump, 6 * scale):
        return None
    return before
