"""Route a given source hydrograph using a monotone distance clock and cumulative volume."""

from __future__ import annotations

import numpy as np
from actual_hold import apply, limited_history, projected
from arrival_cases import Missing, prepare
from duration import classify
from finite_boundary import delays
from split_paths import FIXED

CLOCKS = ("unit", "fast", "variable", "combined")


def advance(q, clock, step_distance):
    """Units are rates and inventories measured in rate times one time step."""
    if not np.isfinite(q).all() or np.min(q) < 0:
        raise Missing("unsupported source volume")
    if np.min(clock) <= 0 or not np.isfinite(clock).all() or step_distance <= 0:
        raise ValueError("Non-positive clock")
    distance = np.r_[0.0, np.cumsum(clock)]
    volume = np.r_[0.0, np.cumsum(q)]
    seen = np.interp(distance - step_distance, distance, volume, left=np.nan)
    delivery = np.diff(seen)
    inventory = volume - seen
    ok = np.isfinite(delivery)
    if not ok.any():
        raise Missing("no arriving water")
    scale = max(1.0, np.sum(abs(q[ok])))
    if np.min(delivery[ok]) < 0 or np.nanmin(inventory) < 0:
        raise ArithmeticError("Negative water")
    if np.sum(abs((np.diff(inventory) + delivery - q)[ok])) > 1.0e-9 * scale:
        raise ArithmeticError("Water lost")
    return delivery, inventory


def speeds(q, past, mode):
    if mode not in CLOCKS:
        raise ValueError("Unknown clock")
    factor = 5.0 / 3 if mode in ("fast", "combined") else 1.0
    if mode in ("variable", "combined"):
        reference = float(np.median(past))
        if not reference > 0 or np.min(q) < 0:
            raise Missing("unusable flow scale")
        return factor * np.clip((q / reference) ** 0.4, 0.5, 2.0)
    return np.full(len(q), factor)


def forecast_modes(name, r, h, anchor, fixed):
    phase = prepare(name, r, {s: v[::4] for s, v in h.items()}, 1)
    clocks = delays(phase)
    fractions = classify(phase, "transit")
    source = {}
    for site in phase.u:
        prefix = limited_history(h[site], phase.cutoff * 4)
        lags = np.array([4 * trial[site] for trial in clocks])
        feed = projected(prefix, FIXED, lags, fractions[site])
        holes = np.flatnonzero(~np.isfinite(prefix))
        begin = int(holes[-1] + 1) if len(holes) else 0
        source[site] = (prefix, feed, begin, lags)
    predictions = {}
    logs = {}
    for key in CLOCKS:
        try:
            delivery = np.zeros_like(feed)
            incoming = np.zeros_like(feed)
            inventory = np.zeros(len(feed) + 1)
            for prefix, feed, begin, lags in source.values():
                routed = feed[begin:]
                rate = speeds(routed, prefix[begin:], key)
                incoming += feed
                delivery[:begin] = np.nan
                inventory[:begin] = np.nan
                for w, gap in zip(FIXED, lags, strict=True):
                    y, s = advance(routed, rate, gap)
                    delivery[begin:] += w * y
                    inventory[begin:] += w * s
            value, budget = apply(anchor, incoming, delivery, inventory)
            if budget["min_rate"] < 0:
                raise Missing("negative effective rate")
            if budget["closure"] >= 1.0e-9:
                raise ArithmeticError("Filtered closure")
            predictions[key] = value
            logs[key] = {
                "closure": budget["closure"],
                "min_rate": budget["min_rate"],
                "volume_Mm3": budget["delivered"],
            }
        except Missing as exc:
            predictions[key] = fixed
            logs[key] = {"fallback": str(exc)}
    if "fallback" in logs["unit"] or not np.allclose(
        fixed, predictions["unit"], rtol=1e-9, atol=1e-8, equal_nan=True
    ):
        raise ArithmeticError("Unit distance clock changed the prior control")
    return predictions, logs
