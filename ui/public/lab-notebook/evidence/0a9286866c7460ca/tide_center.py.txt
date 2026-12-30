"""Forecast the missing half of a centered window, explicitly keeping it an estimate."""

from __future__ import annotations

import numpy as np
from frontier import STEP, Panel, sequence
from phase_projection import LAGS, before, medians
from wave_gate import prior_gates

WIDTH = 100
LEFT = 50
RIGHT = 49
LABELS = ("project", "quarter", "decay")


def forward(x, steps):
    if not 1 <= steps < min(LAGS):
        raise ValueError("Forecast beyond prior analog support")
    p = Panel("history", "blind", "series", 0, 0, x, np.arange(len(x)) * STEP)
    z = sequence(p, 0)
    end = len(x) - 1
    if not len(z.index) or z.index[-1] != end:
        return None, "missing_last"
    if not prior_gates(p, z)["clock_choice"][-1]:
        return None, "no_coherence"
    at = end * STEP
    source = end - LAGS
    older = before(p, z.available, source, at)
    later = before(
        p, z.available, source[None, :] + np.arange(1, steps + 1)[:, None], at
    )
    delta = later - older[None, :]
    if not (np.isfinite(delta).sum(axis=1) >= 2).all():
        return None, "insufficient_analogues"
    return x[-1] + medians(delta), "estimated"


def shift_mean(x):
    """The 51 existing observations and 49 predictions share just the center sample."""
    if len(x) < WIDTH or not np.isfinite(x[-WIDTH:]).all():
        return 0.0, {"reason": "missing_window"}
    estimate, reason = forward(x, RIGHT)
    if estimate is None:
        return 0.0, {"reason": reason}
    # The latest full window ends with the current 51 samples.
    outgoing = x[-WIDTH : -(LEFT + 1)]
    present = x[-(LEFT + 1) :]
    offset = float((estimate.sum() - outgoing.sum()) / WIDTH)
    forecast = float(np.r_[present, estimate].mean())
    if not np.isclose(forecast, x[-WIDTH:].mean() + offset, rtol=1.0e-11, atol=1.0e-10):
        raise ArithmeticError("Window composition")
    return offset, {
        "reason": reason,
        "latest_mean": x[-WIDTH:].mean(),
        "forecast_mean": forecast,
        "replacement_volume_Mm3": offset * STEP * WIDTH / 1.0e6,
        "added_samples": len(estimate),
        "measured": len(present),
    }


def impacts(shift, age, steps):
    elapsed = np.arange(1, steps + 1) / 4 + age
    return {
        "project": np.full(steps, shift),
        "quarter": np.full(steps, 0.25 * shift),
        "decay": shift * np.exp(-elapsed / 25),
    }
