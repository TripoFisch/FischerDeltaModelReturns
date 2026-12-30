"""One current value at a time, with no mutation of any observation or forecast."""

from __future__ import annotations

import numpy as np
from warning_clock import RULES

SCREENS = (*RULES, "relative")
PERTURB = {"tenfold": 10.0, "zero": 0.0, "half": 0.5, "high": 1.25}
OPPORTUNITIES = (24, 72, 168, 240)


def scheduled(p, z):
    hits = []
    stamp = p.stamp(z.index)
    for h in OPPORTUNITIES:
        start = p.stamp(p.start) + h * 3600
        end = start + 6 * 3600
        ids = np.flatnonzero(
            (stamp >= start) & (z.receipt >= start) & (stamp < end) & (z.receipt < end)
        )
        if len(ids):
            hits.append(int(ids[0]))
    return np.array(hits, dtype=int)


def changed(d, new):
    """Apply the same history and cutoffs to one alternative number at every independent decision."""
    if new.shape != d.value.shape:
        raise ValueError("Current values required")
    limits = {
        "ratio": np.maximum(5.0, 2 * abs(d.previous)),
        "envelope": np.maximum(5.0, 2 * np.maximum(abs(d.previous), d.scale)),
        "motion": np.maximum(5.0, np.maximum(0.5 * d.scale, 6 * d.motion)),
        "relative": np.maximum(0.25, np.maximum(0.2 * d.scale, 8 * d.motion)),
    }
    eligible = {**d.eligible, "relative": d.eligible["motion"]}
    return {
        k: eligible[k] & (abs(new - d.previous) > threshold)
        for k, threshold in limits.items()
    }


def clean_check(d):
    natural = changed(d, d.value)
    if any(not np.array_equal(natural[k], d.flags[k]) for k in RULES):
        raise ValueError("Changed natural warnings")
    return natural
