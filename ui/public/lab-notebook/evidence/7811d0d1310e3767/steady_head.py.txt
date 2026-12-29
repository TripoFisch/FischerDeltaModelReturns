"""Separate the mapped path's quasi-steady resistance from its tidal loss."""

from unittest.mock import patch
import numpy as np
from pathlib import Path
import sys
import loop_trial as trial
import loop_pressure as loop

ARMS = ("fullstep", "fulldrag", "fullboth", "twostep", "twoscale", "separate")


def correction(C, q, length, extra, man, area, radius, dt, arm):
    assert arm in ARMS
    v = q[300:]
    friction = man**2 * length / area**2 / radius ** (4.0 / 3.0)
    impulse = length / (9.81 * area * dt)
    drag = friction * extra / length
    mean = loop.trailing(q)
    tide = v - mean
    if arm in ("twostep", "twoscale"):
        head = drag * (mean * abs(mean) + tide * abs(tide))
        loss = 2 * drag * abs(tide)
    else:
        head = drag * v * abs(v)
        loss = 2 * drag * abs(v)
    if arm == "fullboth":
        added = impulse * extra / length
        head += added * (v - q[299:-1])
        impulse += added
    w = impulse + 2 * friction * abs(v) + loss
    assert np.isfinite(w).all() and np.min(w) > 0
    dq = np.zeros_like(v)
    if arm == "separate":
        # Retain the cycle momentum forced by background head. Relax
        # the transient component on each native pressure step.
        average = drag * loop.trailing(q * abs(q))
        residual = head - average
        history = np.zeros(v.shape[1])
        peak = -np.inf
        for t in range(len(dq)):
            history = loop.project(C, w[t], average[t], history, impulse[t])
            instant = loop.project(C, w[t], residual[t], history, 0.0)
            peak = max(peak, instant @ residual[t])
            dq[t] = instant + history
        assert peak <= 1.0e-10
    else:
        static = arm in ("fullstep", "twostep")
        for t in range(len(dq)):
            dq[t] = loop.project(
                C, w[t], head[t], dq[t - 1], 0.0 if static else impulse[t]
            )
        if static:
            assert max((dq * head).sum(1)) <= 1.0e-10
    penalty = ((w - impulse) * dq * dq).sum(1)
    assert min(penalty) >= 0.0
    return dq, dict(
        max_abs=float(abs(dq).max()),
        head_work=float((dq * head).sum()),
        positive_dissipation=float(penalty.sum()),
    )


if __name__ == "__main__":
    with patch.object(loop, "correction", correction):
        trial.trial(Path(sys.argv[1]), sys.argv[2], sys.argv[3:] or ARMS)
