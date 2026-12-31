"""Verify the time support and limit an early gauge correction without later readings."""

import numpy as np
from motion_delta import displacement, persistence
from salinit import M2, H

METHODS = ("lasting", "magnitude", "signed", "phase")


def recent(offers, readings, issue):
    # A later publication can replace a comparison only on a target occurring after it.
    latest = {}
    for cycle, pub, target, value, version in offers:
        if not (
            cycle <= pub < target <= pub + 25 * H
            and issue - 72 * H <= target <= issue
            and target % 900 == 0
            and target in readings
        ):
            continue
        if target not in latest or (pub, cycle) > latest[target][:2]:
            latest[target] = (pub, cycle, readings[target] - value, version)
    stamps = np.asarray(sorted(latest), dtype=np.int64)
    errors = np.array([latest[t][2] for t in stamps])
    if not np.isfinite(errors).all():
        raise ValueError("invalid earlier errors")
    return stamps, errors, [latest[t][3] for t in stamps]


def lasting(h, model, combined, joint):
    x = displacement(h, model)
    p = persistence(x)
    gain = np.divide(
        np.minimum(p, p[-1]), p, out=np.zeros_like(p), where=(p > 0) & (x * x[-1] > 0)
    )
    return combined + gain * (joint - combined)


def signed_limit(proposed, middle):
    direction = np.sign(proposed)
    return direction * np.minimum(np.abs(proposed), np.maximum(0.0, direction * middle))


def early(issue, targets, model, background, stamps, errors):
    if not (
        targets[0] == issue
        and np.all(np.diff(targets) > 0)
        and len(stamps) == len(errors)
        and np.all(np.diff(stamps) > 0)
        and np.all(stamps <= issue)
        and np.all(stamps >= issue - 72 * H)
    ):
        raise ValueError("invalid forecast or history clock")
    curves = dict.fromkeys(METHODS, background)
    if len(stamps) < 12 or np.ptp(stamps) < 12 * H:
        return curves, False, 0
    h = (targets - issue) / H
    w = np.clip(2 - h / 25.0, 0.0, 1.0)
    needed = w > 0
    limit = np.quantile(np.abs(errors), 0.75)
    middle = np.median(errors)
    change = background - model
    offsets = np.abs((targets[needed, None] - stamps[None, :] + M2 / 2) % M2 - M2 / 2)
    by_phase = offsets <= M2 / 8
    centers = np.full_like(h, middle)
    centers[needed] = [
        np.median(errors[choose]) if np.sum(choose) >= 3 else middle
        for choose in by_phase
    ]
    candidates = {
        "magnitude": np.clip(change, -limit, limit),
        "signed": signed_limit(change, middle),
        "phase": signed_limit(change, centers),
    }
    for key, bound in candidates.items():
        curve = background.copy()
        curve[needed] = ((model + bound) * w + background * (1.0 - w))[needed]
        if not (np.isfinite(curve).all() and np.all(curve >= 0)):
            raise ValueError("invalid salt proposal")
        curves[key] = curve
    return curves, True, int(np.sum(by_phase.sum(axis=1) >= 3))
