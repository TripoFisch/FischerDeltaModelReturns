"""Choose a clock per feeder from its prior crest shape."""

from __future__ import annotations

import numpy as np
from actual_hold import apply, limited_history, projected
from arrival_cases import Missing, prepare
from distance_clock import advance, speeds
from duration import classify
from finite_boundary import delays
from pulse_attribution import six_hour
from split_paths import FIXED

LABELS = ("peak_fast", "peak_joint", "blended")


def crest(prefix, travel_h):
    values = six_hour(prefix[-96:])
    if any(v is None for v in values):
        return 0.0, None
    if values[-1] - values[0] <= 0.05 * max(abs(v) for v in values):
        return 0.0, None
    a, b, _ = np.polyfit([-21.0, -15.0, -9.0, -3.0], values, 2)
    if a >= -1.0e-12:
        return 0.0, None
    peak = float(-b / (2 * a))
    if peak < -3 or peak > travel_h:
        return 0.0, peak
    return float(max(0.0, min(1.0, 1.0 - peak / travel_h))), peak


def packet(p, h):
    clock = delays(p)
    fractions = classify(p, "transit")
    data = {}
    for k in p.u:
        prefix = limited_history(h[k], p.cutoff * 4)
        gap = np.array([4 * c[k] for c in clock])
        feed = projected(prefix, FIXED, gap, fractions[k])
        holes = np.flatnonzero(~np.isfinite(prefix))
        start = int(holes[-1] + 1) if len(holes) else 0
        data[k] = (prefix, feed, gap, start)
    return data


def clocks_for(data, anchor, blend, fixed):
    _, feed, _, _ = next(iter(data.values()))
    arrive = np.zeros_like(feed)
    store = np.zeros(len(feed) + 1)
    incoming = np.zeros_like(feed)
    try:
        for site, (prefix, feed, gap, start) in data.items():
            incoming += feed
            arrive[:start] = np.nan
            store[:start] = np.nan
            if (
                not np.isclose(sum(blend[site].values()), 1.0)
                or min(blend[site].values()) < 0
            ):
                raise ValueError("Weights")
            for mode, fraction in blend[site].items():
                if not fraction:
                    continue
                rate = speeds(feed[start:], prefix[start:], mode)
                for distance, share in zip(gap, FIXED, strict=True):
                    y, s = advance(feed[start:], rate, distance)
                    arrive[start:] += fraction * share * y
                    store[start:] += fraction * share * s
        value, terms = apply(anchor, incoming, arrive, store)
        if terms["min_rate"] < 0:
            raise Missing("negative effective rate")
        if terms["closure"] >= 1e-9:
            raise ArithmeticError("Travel closure")
        return value, {"closure": terms["closure"], "min_rate": terms["min_rate"]}
    except Missing as e:
        return fixed.copy(), {"fallback": str(e)}


def trial(name, r, h, anchor, ctl):
    p = prepare(name, r, {s: v[::4] for s, v in h.items()}, 1)
    data = packet(p, h)
    info = {k: crest(h[k], r["dist_m"][k] / 3600.0) for k in data}
    pred = {}
    logs = {}
    for option in ("combined", *LABELS):
        mode = "fast" if option == "peak_fast" else "combined"
        rules = {}
        for k, (fraction, _) in info.items():
            weight = (
                fraction
                if option == "blended"
                else float(fraction > 0.0 or option == "combined")
            )
            rules[k] = {mode: weight, "unit": 1.0 - weight}
        if not any(w[mode] for w in rules.values()):
            pred[option] = ctl.copy()
            logs[option] = {"inactive": True}
        else:
            pred[option], logs[option] = clocks_for(data, anchor, rules, ctl)
    return pred, {"branches": info, "actions": logs}
