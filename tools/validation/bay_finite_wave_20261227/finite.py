"""Limit a translated anomaly after the last observed water change arrives."""
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
FLOW = HERE.parent / "bay_confluence_20261227"
sys.path.insert(0, str(FLOW))
import network as n

WIDTH = 25 * n.H
METHODS = ("pulse", "recent", "relay")


def blend(value, lead, delay, end=0.0):
    """Preserve known transit. Join the assumed future level over a tidal day."""
    fraction = np.clip((lead - delay) / WIDTH, 0., 1.)
    return (1. - fraction) * value + fraction * end


def component(past, t, lead, k, delay):
    # Subtract precisely the mean arriving in the same 100-sample FPT window.
    all_times = np.r_[n.PRIOR, lead]
    earlier = n.project(past, k, t, all_times, delay)
    reference = np.mean(earlier[:100])
    moving = earlier[100:] - reference
    # Later arrivals are sampled at the actual source times ending at issue.
    last = n.project(past, k, t, n.PRIOR + delay, delay)
    target = last.mean() - reference
    return moving, blend(moving, lead, delay), blend(moving, lead, delay, target)


def anomalies(past, t, lead, lag):
    v, vp, vr = component(past, t, lead, n.V, lag[n.V])
    a, ap, ar = component(past, t, lead, n.A, lag[n.A])
    result = {"american": v + a, "pulse": vp + ap, "recent": vr + ar}
    if n.W in lag and n.C in lag:
        upstream = n.verona(past, t, np.maximum(0., lead - lag[n.V]), lag)["colusa"]
        path = lag[n.V] + lag[n.W] + lag[n.C]
        signal = v + np.where(lead > lag[n.V], upstream, 0.)
        result["relay"] = blend(signal, lead, path) + ap
    return result
