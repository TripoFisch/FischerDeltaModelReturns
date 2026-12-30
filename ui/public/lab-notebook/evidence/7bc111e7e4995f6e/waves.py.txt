"""Predict slow change and local temperature cycles on separate clocks."""

import sys
import numpy as np
from clock_scores import DT, HOUR, main

DAY = 24 * HOUR
TIDE = 745 * 60


def basis(time):
    sun = time * (2 * np.pi / DAY)
    moon = time * (2 * np.pi / TIDE)
    return np.column_stack(
        (
            np.ones(len(time)),
            time / DAY,
            np.sin(sun),
            np.cos(sun),
            np.sin(moon),
            np.cos(moon),
        )
    )


def fit(past, origin):
    t = np.array(sorted(past)) - origin
    assert -7 * DAY < min(t) <= max(t) <= 0
    y = np.array([past[int(s) + origin] for s in t])
    count = len(set((-t) // DAY))
    X = basis(t)
    info = dict(days=count, condition=None, solar=None, tide=None)
    if len(t) < 480 or count < 7:
        return None, info
    number = float(np.linalg.cond(X))
    info["condition"] = number
    if number >= 100:
        return None, info
    coeff = np.linalg.lstsq(X, y, rcond=None)[0]
    info.update(
        solar=float(np.linalg.norm(coeff[2:4])), tide=float(np.linalg.norm(coeff[4:]))
    )
    return coeff, info


def smooth(t, y):
    assert np.all(np.diff(t) == DT) and t[0] == DT and len(t) >= 100
    roll = np.convolve(y, np.ones(100) / 100, mode="valid")
    return np.interp(t, (t[:-99] + t[99:]) * 0.5, roll)


def apply(origin, lead, past, held, model, anchor, shifted, *, replay=None):
    coeff, report = fit(past, origin)
    slow = smooth(lead, model)
    slow = slow - slow[0] + anchor
    previous = basis(np.array([s - origin for s in past if origin - s < 25 * HOUR]))
    harmonics = basis(lead) - previous.mean(axis=0)
    taper = np.maximum(1 - lead / (25 * HOUR), 0.0)

    def join(values):
        return values + taper * (held - values[0])

    if coeff is None:
        sun = both = slow
    else:
        sun = slow + harmonics[:, 2:4] @ coeff[2:4]
        both = sun + harmonics[:, 4:] @ coeff[4:]
    return dict(both=join(both), sun=join(sun), slow=join(slow)), report


if __name__ == "__main__":
    main(sys.argv, apply, 168)
