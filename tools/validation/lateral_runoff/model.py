"""Independent event-loss accounting; no discharge observation is an input."""
from __future__ import annotations

import numpy as np


def event_losses(rain_mm, duration_h, initial_mm, constant_mm_h, impervious):
    """Uniform within each interval, exact split at initial-loss exhaustion.

    Initial loss has no recovery. This is deliberately an event model, not
    continuous soil moisture or an exact reproduction of a CVHS S-graph.
    """
    rain = np.asarray(rain_mm, dtype=float)
    initial = np.asarray(initial_mm, dtype=float)
    rate = np.asarray(constant_mm_h, dtype=float)
    imp = np.asarray(impervious, dtype=float)
    if (rain.ndim != 2 or initial.shape != rain.shape[1:] or rate.shape != initial.shape
            or imp.shape != initial.shape or duration_h <= 0
            or not all(np.isfinite(x).all() for x in (rain, initial, rate, imp))
            or min(rain.min(), initial.min(), rate.min(), imp.min()) < 0 or imp.max() > 1):
        raise ValueError("invalid or missing event forcing/parameters")
    deficit = initial.copy()
    output, retained, infiltrated = [], [], []
    for depth in rain:
        fill = np.minimum(depth, deficit)
        deficit -= fill
        remaining = depth - fill
        wet_hours = np.divide(remaining * duration_h, depth, out=np.zeros_like(depth), where=depth > 0)
        infiltration = np.minimum(remaining, rate * wet_hours)
        excess = depth * imp + (remaining - infiltration) * (1 - imp)
        output.append(excess)
        retained.append(fill * (1 - imp))
        infiltrated.append(infiltration * (1 - imp))
    out, retain, infil = map(np.asarray, (output, retained, infiltrated))
    error = rain - out - retain - infil
    return {"excess_mm": out, "initial_loss_mm": retain, "constant_loss_mm": infil,
            "remaining_initial_deficit_mm": deficit,
            "maximum_water_balance_error_mm": float(np.abs(error).max())}


def daily_allocation_bounds(ends, daily_volume, start, end):
    """Bounds for rain falling inside a window, not bounds for outlet flux.

    A daily total straddling an edge could fall entirely on either side.
    All relevant days must be observed. No daily intensity is invented.
    """
    times, volumes = np.asarray(ends, dtype=int), np.asarray(daily_volume, dtype=float)
    if times.shape != volumes.shape or times.ndim != 1 or not np.all(np.diff(times) == 86400):
        return None
    overlap = np.maximum(0, np.minimum(times, end) - np.maximum(times - 86400, start))
    selected = overlap > 0
    if (end <= start or np.any(volumes[selected] < 0) or not np.isfinite(volumes[selected]).all()
            or int(overlap.sum()) != end - start):
        return None
    full = overlap == 86400
    return {"minimum_m3": float(volumes[full].sum()), "maximum_m3": float(volumes[selected].sum()),
            "uniform_within_day_m3": float((volumes[selected] * overlap[selected] / 86400).sum()),
            "partial_days": int(np.sum(selected & ~full))}
