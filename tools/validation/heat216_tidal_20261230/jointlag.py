"""Separate heating, motion and the starting baseline at a thermometer."""

import numpy as np
from heatdelay import lagged
from sections import review
from tideflow import result, speed, trailing

MODES = ("joint", "volume", "excursion", "independent")


def respond(frame, signals):
    t0 = len(frame.observed_clock)
    prior = frame.observed
    z = np.array(signals).T
    hours = (frame.observed_clock - frame.issue) / 3600
    valid = np.isfinite(prior) & np.isfinite(z[:t0]).all(axis=1)
    _, rev, counts = np.unique(
        np.ceil(hours[valid]), return_inverse=True, return_counts=True
    )
    if len(counts) < 120:
        return frame.base, {"fallback": "history"}
    last = np.flatnonzero(valid)[-1]
    if frame.observed_clock[last] != frame.last:
        return frame.base, {"fallback": "anchor"}
    hist = z[:t0][valid]
    scales = hist.std(axis=0)
    if min(scales) < 1e-9:
        return frame.base, {"fallback": "constant"}
    z1 = np.clip(z, hist.min(axis=0), hist.max(axis=0))
    unit = (z1 - hist.mean(axis=0)) / scales
    weights = 1 / np.sqrt(counts[rev])
    design = np.column_stack((np.ones(t0), hours / 24, unit[:t0]))
    solution, _, rank, sv = np.linalg.lstsq(
        design[valid] * weights[:, None], prior[valid] * weights, rcond=None
    )
    if rank != len(solution) or sv[0] >= 1000 * sv[-1]:
        return frame.base, {"fallback": "rank"}
    if solution[2] < 0:
        return frame.base, {"fallback": "negative heat"}
    curve = (unit[t0:] - unit[last]) @ solution[2:]
    return frame.base + frame.damping * (curve - frame.fast), {
        "hours": len(counts),
        "condition": float(sv[0] / sv[-1]),
        "solar": float(solution[2]),
    }


def effect(frame, name, *_):
    light = lagged(
        frame.sun,
        frame.stage_volume / frame.area,
        np.full_like(frame.sun, 1 / 86400, dtype=float),
    )
    v = speed(frame, name)
    motion = v - trailing(v)
    section = frame.stage_volume - trailing(frame.stage_volume)
    moved = trailing(motion, 12) * 10800
    out = {}
    meta = {}
    for k, inputs in zip(
        MODES[:3],
        ((light, motion, section), (light, section), (light, motion, moved)),
        strict=True,
    ):
        out[k], meta[k] = respond(frame, inputs)
    air, _ = result(frame, (light,), solar=True)
    tide, _ = result(frame, (section, motion))
    out["independent"] = air + tide - frame.base
    return out, meta


if __name__ == "__main__":
    review("jointlag", MODES, effect)
