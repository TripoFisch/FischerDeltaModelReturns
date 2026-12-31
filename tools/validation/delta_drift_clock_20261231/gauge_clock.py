"""Earlier forecasts and observations on a common clock. Never interpolate readings."""

from bisect import bisect_left
from collections import defaultdict

import numpy as np
from early_context import early
from salinit import H

TRIALS = ("clock_signed", "clock_phase", "calibrated")


def align(offers, known, issue):
    """At most one comparison per reading, from the latest bracketing publication."""
    grouped = defaultdict(dict)
    for cycle, pub, target, x, alt in offers:
        if cycle <= pub < target <= pub + 25 * H and issue - 72 * H <= target <= issue:
            curve = grouped[pub, cycle]
            if target in curve:
                raise ValueError("duplicate forecast time")
            curve[target] = (x, alt)
    found = {}
    for key, curve in sorted(grouped.items()):
        pub, cycle = key
        times = sorted(curve)
        for o, obs in known.items():
            if not pub < o <= issue:
                continue
            i = bisect_left(times, o)
            if i == len(times):
                continue
            right = times[i]
            if right == o:
                left = right
            elif i > 0 and right - times[i - 1] <= H:
                left = times[i - 1]
            else:
                continue
            w = (o - left) / (right - left) if left != right else 0.0
            x, a = curve[left]
            y, b = curve[right]
            model = x + w * (y - x)
            proposal = a + w * (b - a)
            found[o] = (cycle, obs - model, proposal - model, left == right)
    return [(stamp, *found[stamp]) for stamp in sorted(found)]


def fraction(rows):
    # The minimizer of sum |innovation - gain * proposed change| is a
    # weighted median. Zero changes convey no information about this gain.
    support = [r for r in rows if abs(r[3]) > 1e-10]
    if (
        len(support) < 12
        or support[-1][0] - support[0][0] < 12 * H
        or len({r[1] for r in support}) < 2
    ):
        return None
    ratios = sorted((error / change, abs(change)) for _, _, error, change, _ in support)
    half = sum(w for _, w in ratios) / 2
    running = 0.0
    for value, weight in ratios:
        running += weight
        if running >= half:
            return min(1.0, max(0.0, float(value)))
    raise ValueError("nonfinite changes")


def propose(issue, targets, model, lasting, history, paired):
    stamps = np.array([r[0] for r in history], dtype=np.int64)
    errors = np.array([r[2] for r in history])
    candidates, active, _ = early(issue, targets, model, lasting, stamps, errors)
    gain = fraction(paired)
    scale = 1.0 if gain is None else gain
    h = (targets - issue) / H
    corrected = lasting.copy()
    before = h < 50
    z = (1 - scale) * np.clip(2 - h[before] / 25, 0, 1)
    corrected[before] = model[before] * z + lasting[before] * (1 - z)
    curves = {
        "clock_signed": candidates["signed"],
        "clock_phase": candidates["phase"],
        "calibrated": corrected,
    }
    for arr in curves.values():
        if not (
            np.isfinite(arr).all()
            and np.all(arr >= 0)
            and np.array_equal(arr[~before], lasting[~before])
        ):
            raise ValueError("changed late or invalid prediction")
    return curves, active, gain
