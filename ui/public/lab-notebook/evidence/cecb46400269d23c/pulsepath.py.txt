"""Test transport of a donor heat increment with confidence set upon entry."""

import numpy as np
from scenes import review, transport

MODES = ("entry", "arrival", "twice")


def effect(frame, *_):
    rate = frame.response
    steps = frame.steps
    proposals = {
        "entry": frame.physical + transport(rate, steps * frame.damping[1:]),
        "arrival": frame.physical + frame.trend,
        "twice": frame.physical + transport(rate**2, steps),
    }
    return proposals, {
        "lowest_damping": float(frame.damping.min()),
        "max_increment": float(np.abs(steps).max()),
    }


if __name__ == "__main__":
    review("pulsepath", MODES, effect)
