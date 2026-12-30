"""Does the original point forecast remain valuable while starting heat survives?"""

import numpy as np
from terms import retained
from trial import Experiment, Forecast

MODES = ("capacity", "reverse", "one_day")


def predictions(s):
    a = s.original
    keep = retained(a.cost)
    weights = (keep, 1 - keep, np.exp(-s.days))
    return {
        name: Forecast(
            w * a.forecast + (1 - w) * s.paired, w * a.water + (1 - w) * s.matched
        )
        for name, w in zip(MODES, weights, strict=True)
    }


STUDY = Experiment("changeblend", MODES, predictions)

if __name__ == "__main__":
    from history_lock import run

    run([STUDY])
