"""A finite-volume change of arrival timing with equal start and end inventory."""

from __future__ import annotations

import numpy as np
from actual_hold import AHEAD, ORIGIN, START, STEP, apply, centered, fallback, travel
from arrival_cases import Missing, prepare
from duration import classify
from finite_boundary import delays
from split_paths import FIXED
from tide_center import RIGHT, shift_mean

NAMES = ("half", "inventory", "aligned")


def perturb(q, store, increment, offset, first):
    time = np.arange(len(q) - first + 1) / 4.0
    displaced = 4 * increment * time * (np.exp(-time / 50) - np.exp(-time[-1] / 50))
    changed = q.copy()
    changed[first:] += np.diff(displaced)
    carried = store.copy()
    carried[first:] -= displaced
    if not (np.isfinite(carried[first:]).all() and np.isfinite(changed[first:]).all()):
        raise ArithmeticError("Missing inventory")
    minimum = min(np.min(changed[first:]), np.min(changed[first:] + offset))
    if minimum < 0 or np.min(carried[first:]) < 0:
        raise Missing("insufficient water")
    delta = changed[first:] - q[first:]
    residual = np.diff(carried[first:] - store[first:]) + delta
    net = STEP * delta.sum()
    if (
        abs(net) >= 1
        or np.sum(abs(residual)) * STEP >= 1
        or np.any(carried[[first, -1]] != store[[first, -1]])
    ):
        raise ArithmeticError("Inventory closure")
    return (
        changed,
        carried,
        {
            "raw_net_m3": net,
            "fidelity_m3": STEP * np.sum(abs(residual)),
            "max_storage_change_Mm3": STEP * np.max(abs(displaced)) / 1.0e6,
            "min_rate": minimum,
            "min_storage_Mm3": STEP * np.min(carried[first:]) / 1.0e6,
        },
    )


def model(name, route, t, age, prefix, feed, baseline, original_fallback):
    fixed = baseline["fixed"]
    result = {k: fixed.copy() for k in NAMES}
    x = prefix[route["target"]]
    last = ORIGIN - age * 4
    if len(x) - 1 != last:
        raise ValueError("Unsupported age")
    correction, phase = shift_mean(x)
    proof = {"phase": phase, "reported_age": age, "cases": {}}
    if "fixed" in original_fallback:
        proof["skip"] = "original fixed fallback"
        return result, proof
    if phase["reason"] != "estimated" or age * 4 > RIGHT:
        proof["skip"] = "unsupported timing"
        return result, proof
    anchor = fallback(feed, t, x)
    try:
        p = prepare(name, route, {s: v[::4] for s, v in prefix.items()}, age)
        u, a, stock = travel(p, prefix, FIXED, delays(p), classify(p, "transit"))
        recreated, _ = apply(anchor, u, a, stock)
    except Missing:
        proof["skip"] = "incomplete feeders"
        return result, proof
    if not np.allclose(recreated, fixed, equal_nan=True):
        raise ValueError("Fixed route mismatch")
    center = centered(a, anchor.width)
    offset = anchor.held - center[anchor.time]
    change = center[last] - center[anchor.time]
    gap = correction - change
    proof.update(
        phase_change=correction, routed_change=change, residual=gap, offset=offset
    )
    options = {
        "half": 0.5 * gap,
        "inventory": gap,
        "aligned": gap if correction * change > 0 else 0.0,
    }
    for k, value in options.items():
        if value == 0:
            proof["cases"][k] = {"skip": "no agreed shift"}
            continue
        try:
            changed, water, detail = perturb(a, stock, value, offset, START)
        except Missing as exc:
            proof["cases"][k] = {"skip": str(exc)}
            continue
        y, terms = apply(anchor, u, changed, water)
        difference = y - fixed
        unfiltered = changed[START:] - a[START:]
        if len(unfiltered) != AHEAD:
            raise ValueError("Horizon changed")
        valid = np.isfinite(difference)
        raw_inside = unfiltered[valid].sum() * STEP
        raw_else = unfiltered[~valid].sum() * STEP
        filtered = difference[valid].sum() * STEP
        term = (difference[valid] - unfiltered[valid]).sum() * STEP
        if abs(filtered - (term - raw_else)) >= 1:
            raise ArithmeticError("Filter closure")
        detail.update(
            filtered_m3=filtered,
            edge_m3=raw_else,
            raw_interior_m3=raw_inside,
            filter_term_m3=term,
            delivery=terms,
        )
        result[k] = y
        proof["cases"][k] = detail
    return result, proof
