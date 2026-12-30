"""Substitute only the transferred heat trend, retaining local cooling and forcing."""

import numpy as np
from terms import carry
from trial import Experiment, Forecast

MODES = ["local", "reverse", "median"]


def replace_trend(target, increment):
    return target.forecast + target.retention * (
        carry(increment, target.cost) - target.trend
    )


def predictions(s):
    increments = np.array([np.median(f.increments, axis=0) for f in s.all])

    def regional(d):
        return Forecast(0.5 * sum(replace_trend(f, d) for f in s.extra), s.matched)

    return {
        "local": regional(increments[0]),
        "reverse": Forecast(
            replace_trend(s.original, 0.5 * (increments[1] + increments[2])),
            s.original.water,
        ),
        "median": regional(np.median(increments, axis=0)),
    }


STUDY = Experiment("changecross", MODES, predictions)
if __name__ == "__main__":
    from history_lock import run

    run([STUDY])
