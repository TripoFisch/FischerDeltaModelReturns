"""An hourly-balanced pre-issue response to simulated water movement."""

import numpy as np
from dailyrange import basis
from sections import review, through

MODES = ("stage_speed", "excursion_speed", "stage")


def trailing(v, length=96):
    if len(v) < length:
        raise ValueError("Need at least a complete trailing window")
    return np.pad(
        np.convolve(v, np.ones(length) / length, mode="valid"),
        (length - 1, 0),
        constant_values=np.nan,
    )


def speed(frame, name):
    return through(frame, name) * frame.length / frame.stage_volume


def result(frame, features, solar=False):
    """Fit no later than the last local thermometer sample. Never use later truth."""
    nt = len(frame.observed_clock)
    hours = (np.r_[frame.observed_clock, frame.t] - frame.issue) / 3600
    assert nt == 672 and hours[nt - 1] == 0 and hours[nt] == 0.25
    values = np.column_stack(features)
    if not np.isfinite(values[nt:]).all():
        return frame.base, {"fallback": "missing physics"}
    before = np.isfinite(frame.observed) & np.isfinite(values[:nt]).all(axis=1)
    _, inv, n = np.unique(
        np.ceil(hours[:nt][before]), return_inverse=True, return_counts=True
    )
    if len(n) < 120:
        return frame.base, {"fallback": "history"}
    last = np.flatnonzero(before)[-1]
    if frame.observed_clock[last] != frame.last:
        return frame.base, {"fallback": "anchor"}
    data = values[:nt][before]
    bottom = data.min(axis=0)
    top = data.max(axis=0)
    deviation = data.std(axis=0)
    if np.min(deviation) < 1e-9:
        return frame.base, {"fallback": "constant"}
    bounded = np.clip(values, bottom, top)
    signals = (bounded - data.mean(axis=0)) / deviation
    clipped = float(np.any(bounded[nt:] != values[nt:], axis=1).mean())
    # Replace the lunar pair when motion is supplied, or the diurnal pair with a solar response.
    original = basis(hours)
    pair = original[:, 4:6] if solar else original[:, 2:4]
    design = np.column_stack((original[:, :2], pair, signals))
    weights = 1 / np.sqrt(n[inv])
    matrix = design[:nt][before] * weights[:, None]
    fitted, _, rank, sv = np.linalg.lstsq(
        matrix, frame.observed[before] * weights, rcond=None
    )
    if rank != design.shape[1] or sv[0] >= 1e3 * sv[-1]:
        return frame.base, {"fallback": "conditioning"}
    if solar and fitted[-1] < 0:
        return frame.base, {"fallback": "negative heat"}
    cycle = (design[nt:, 2:] - design[last, 2:]) @ fitted[2:]
    proposal = frame.base + frame.damping * (cycle - frame.fast)
    return proposal, {
        "hours": len(n),
        "condition": float(sv[0] / sv[-1]),
        "bounded": clipped,
    }


def effect(frame, name, *_):
    mean = speed(frame, name)
    motion = mean - trailing(mean)
    volume = frame.stage_volume - trailing(frame.stage_volume)
    excursion = trailing(motion, 12) * 10800
    values = {}
    summary = {}
    for key, x in zip(
        MODES, ((volume, motion), (excursion, motion), (volume,)), strict=True
    ):
        values[key], summary[key] = result(frame, x)
    return values, summary


if __name__ == "__main__":
    review("tideflow", MODES, effect)
