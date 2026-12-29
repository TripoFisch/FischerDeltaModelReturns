"""Uncertain sample location, surviving water and repeated evidence.

Layer the hypotheses on the original restart without changing its reference,
the salt solver, or the observations used to evaluate it.
"""

from unittest.mock import patch
import sys

import numpy as np

import localization as loc
import tidal_gain
from network_trial import issue_water

ARMS = {
    "meanreach": ("expectation", False, "repeat"),
    "medianreach": ("typical", False, "repeat"),
    "uncertainreach": ("triangle", True, "repeat"),
    "uncertainmean": ("expectation", True, "repeat"),
    "quietreach": ("triangle", False, "quiet"),
    "quietmean": ("expectation", False, "quiet"),
    "centralreach": ("triangle", False, "overlap"),
    "centralmean": ("expectation", False, "overlap"),
}


def footprint(x, q, volume, n, shape, uncertain):
    def at(pos):
        if shape == "triangle":
            return tidal_gain.extent(pos, q, volume, shape, n)
        return loc.decay(pos, q, volume, n, shape)

    if uncertain:
        return (
            0.25 * at(max(0.0, x - 1 / n))
            + 0.5 * at(x)
            + 0.25 * at(min(1.0, x + 1 / n))
        )
    return at(x)


def margin(signal, variance):
    return np.sign(signal) * np.maximum(0.0, abs(signal) - np.sqrt(variance))


# Expose these two functions for paired sensor perturbations.
proposal = tidal_gain.proposal
research_start = loc.research_start


def state(*args, mode, **kw):
    shape, uncertain, rule = ARMS[mode]
    # loc.state owns the guarded prior, the variance multiplier, positivity
    # constraint and mass ledger. Preserve its skip logic on an omission.
    original = loc.decay

    def local(x, q, volume, n, _mode):
        with patch.object(loc, "decay", original):
            return footprint(x, q, volume, n, shape, uncertain)

    def signal(*inputs):
        method = "overlap" if rule == "overlap" else "repeat"
        y, rows, var, xx = proposal(*inputs[:-1], method)
        if rule == "quiet":
            y = margin(y, var)
        return y, rows, var, xx

    with patch.object(loc, "proposal", signal), patch.object(loc, "decay", local):
        return loc.state(*args, mode="spreadtwice", **kw)


if __name__ == "__main__":
    with patch.object(issue_water, "initialize", state):
        for name in sys.argv[2:] or ARMS:
            issue_water.replay(sys.argv[1], name)
