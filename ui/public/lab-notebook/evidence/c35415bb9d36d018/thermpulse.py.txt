"""Filter new thermal arrivals from their time of entry rather than launch."""

import numpy as np
import thermdecay
from thermfront import run

METHODS = ("progress", "daily_mix", "full_decay")


def integrate(difference, survival):
    factors = survival[1:] / survival[:-1]
    assert survival[0] == 1 and np.all((factors > 0) & (factors <= 1))
    out = np.empty_like(difference)
    out[0] = difference[0]
    for j, ratio in enumerate(factors, 1):
        out[j] = ratio * out[j - 1] + (difference[j] - difference[j - 1])
    return out


def additional(pred, survival):
    local = pred["channel"]
    return {
        "progress": local + integrate(pred["routine"] - local, survival),
        "daily_mix": local + integrate(pred["whole"] - local, survival),
        "full_decay": local + (pred["whole"] - local) * survival,
    }


def prepare(db, d, cols, times, values, meta):
    record = {}
    prior, log = thermdecay.prepare(db, d, cols, times, values, meta, record)

    def apply(site, pred, detail):
        prior(site, pred, detail)
        pred.update(additional(pred, record[site]))
        for key in METHODS:
            x = pred[key]
            assert np.isfinite(x).all() and -2 <= x.min() <= x.max() <= 45

    return apply, log


if __name__ == "__main__":
    run("thermpulse", prepare)
