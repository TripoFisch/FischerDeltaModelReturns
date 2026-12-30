"""Compare physical ensemble forecasts, without blending model states."""

from functools import lru_cache

import numpy as np
from pairedair import BASE, KINDS, run

OPTIONS = ("equal", "third", "marine")
NAMES = (*BASE, *(label + "_" + k for label in OPTIONS for k in KINDS))


@lru_cache(maxsize=1)
def fraction(d):
    from energybias import SEASON, archive, fingerprint

    archived = archive(d)
    assert fingerprint(archived) == SEASON["runs"][d]["fields_sha256"]
    alpha = archived["alpha"]
    assert (alpha >= 0).all() and (alpha <= 1).all()
    return archived["times"], alpha


def combine(d, t, series):
    from energybias import SEASON

    valid, f = fraction(d)
    assert t[0] > SEASON["runs"][d]["issue"] and t[-1] <= valid[-1]
    travel = np.interp(t, valid, f)
    result = {k: series[k] for k in BASE}
    for label in OPTIONS:
        for k in KINDS:
            a = series["regional_" + k]
            b = series["difference_" + k]
            if label == "equal":
                v = 0.5 * (a + b)
            elif label == "third":
                v = (a + b + series[k]) / 3
            else:
                v = travel * a + (1 - travel) * b
            result[label + "_" + k] = v
    return result


if __name__ == "__main__":
    run("airsplit", NAMES, combine)
