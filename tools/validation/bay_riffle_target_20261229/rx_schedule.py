"""Fixed public target days. Use dates known before all launches."""

import numpy as np
from forcing_source import DAY, stamp

CENTRE = np.array([60.0, 58.0, 52.0, 51.0])
DELTAS = np.diff(CENTRE)
BAND = 4 * 5.0 / 9
OFFSETS = ("08-16", "09-01", "10-01")


def marks(y):
    assert y in (2023, 2024, 2026)
    return np.array([stamp(f"{y}-{s}") for s in OFFSETS])


def aim(y, issue, n=1, kind="on", offset=0):
    # A 24-hour water period starts on the named target day.
    # Issue labels the end of the previous day in fixed standard time.
    day = issue[:, None] + np.arange(-1, 14) * DAY
    lag = (day[..., None] - marks(y)) / DAY - offset
    if kind == "early":
        lag += n - 1
    elif kind == "centered":
        lag += (n - 1) / 2
    else:
        assert kind == "on"
    weight = np.clip((lag + 1) / n, 0, 1)
    return (CENTRE[0] + weight @ DELTAS - 32) * 5 / 9


def move(a):
    return a[:, 1:] - a[:, :1]


def project(s, targets, tau=0.0, width=0.0, bounded=False):
    # A slow adjustment updates only the forecast state. No future water
    # readings determine whether a target will actually be attained.
    value = s.copy()
    path = []
    for j in range(1, targets.shape[1]):
        midpoint = targets[:, j]
        destination = np.clip(value, midpoint - width, midpoint + width)
        jump = destination - value
        if bounded:
            jump = np.clip(jump, targets[:, j] - targets[:, j - 1], 0.0)
        value = value + jump * (-np.expm1(-1 / tau) if tau else 1.0)
        path.append(value - s)
    return np.stack(path, axis=1)


def alternatives(y, x):
    t = x["start"]
    q = x["history"][:, -1, 1]
    src = aim(y, t)
    d = move(src)
    out = {
        "step": d,
        "target": src[:, 1:] - q[:, None],
        "half": 0.5 * d,
        "reverse": -d,
        "band": project(q, src, width=BAND),
        "partial": project(q, src, bounded=True),
        "three": project(q, src, tau=3.0),
        "week": project(q, src, tau=7.0),
        "shift_early": move(aim(y, t, offset=-14)),
        "shift_late": move(aim(y, t, offset=14)),
    }
    for span in (3, 7):
        for k in ("early", "centered", "on"):
            target = aim(y, t, n=span, kind=k)
            out[f"{k}_{span}"] = move(target)
            out[f"bounded_{k}_{span}"] = project(q, target, bounded=True)
    return out
