"""Transfer the already fixed wave and rate check to two station estimates."""

import sys
from pathlib import Path

import numpy as np
from clock_transition import ramp
from freeze_shape import BASE, freeze
from pulse_clock import adjust, earlier, infer

METHODS = ("direct", "taper", "half", "both")


def midpoint(samples, x):
    shifts = infer(samples, x)
    return 0.5 * (adjust(x, shifts["wave"]) + adjust(x, shifts["limb"]))


def shared(a, b):
    return np.where(a * b > 0, np.sign(a) * np.minimum(abs(a), abs(b)), 0.0)


def predict(y, mean, lag, guard):
    np.testing.assert_array_equal(mean, 0.5 * (lag + guard))
    samples = earlier(y)
    decay = np.exp(-np.arange(1, len(mean) + 1) / 480.0)
    full = midpoint(samples, mean)
    common = shared(midpoint(samples, lag), midpoint(samples, guard))
    changes = (full, ramp(len(mean)) * full, 0.5 * full, common)
    return {
        k: np.maximum(0.0, mean + decay * v)
        for k, v in zip(METHODS, changes, strict=True)
    }


if __name__ == "__main__":
    dest = Path(sys.argv[2])
    if sys.argv[1] == "freeze":
        freeze(dest, METHODS, predict)
    elif sys.argv[1] == "assess":
        from score_shape import score

        score(dest, dest, BASE + METHODS, Path(__file__).with_name("receipts.json"))
    elif sys.argv[1] == "compare":
        from compare_station import compare

        compare(dest, METHODS)
    else:
        raise ValueError("expected freeze, assess or compare")
