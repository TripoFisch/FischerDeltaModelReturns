"""Standalone research shadow. No solver, station, archive or network dependency.

Positive modeled discharge enters the domain. Return forecasts of two sensor
concentrations, not a water-column average or boundary flux. All clocks are
UTC epoch seconds. A pair's receipt is when BOTH readings were available.
"""

import numpy as np


def predict(
    issue,
    clock,
    discharge,
    observed_at,
    received_at,
    concentration,
    *,
    style="wake",
    tide_seconds=745 * 60,
):
    """Return one row per five-minute hydraulic step after the issue.

    Reject unsupported inputs explicitly. No hidden data imputation, inference
    of missing receipts, published-model fallback or negative truncation.
    """
    clock = np.asarray(clock)
    q = np.asarray(discharge, dtype=float)
    t = np.asarray(observed_at)
    receipts = np.asarray(received_at)
    y = np.asarray(concentration, dtype=float)
    if not isinstance(issue, (int, np.integer)) or issue % 900:
        raise ValueError("Issue must be on the quarter hour")
    if any(x.ndim != 1 or x.dtype.kind not in "iu" for x in (clock, t, receipts)):
        raise ValueError("Integer UTC times required")
    clock, t, receipts = (x.astype(np.int64) for x in (clock, t, receipts))
    if (
        len(clock) < 2
        or not np.all(np.diff(clock) == 300)
        or issue not in clock
        or issue >= clock[-1]
        or q.shape != clock.shape
        or not np.isfinite(q).all()
    ):
        raise ValueError("Hydraulic clock or discharge mismatch")
    if (
        not np.isfinite(tide_seconds)
        or tide_seconds <= 0
        or y.shape != (len(t), 2)
        or receipts.shape != t.shape
        or np.any(t % 900)
        or np.any(np.diff(t) <= 0)
        or np.any(receipts < t)
        or np.any(t > issue)
    ):
        raise ValueError("Invalid observation time, receipt or units")
    usable = (receipts <= issue) & (t >= issue - 7 * 86400)
    t, y = t[usable], y[usable]
    recent = t > issue - 25 * 3600
    if (
        len(t) < 384
        or recent.sum() < 64
        or np.max(np.diff(np.r_[t, issue])) > 6 * 3600
        or t[0] < clock[0]
        or not np.isfinite(y).all()
        or y.min() < 0
    ):
        raise ValueError("Insufficient confirmed sensor history")
    start = np.searchsorted(clock, issue, side="right")
    fit = np.searchsorted(clock, t)
    if np.any(clock[fit] != t):
        raise ValueError("Off-clock samples")

    # A signed tide, its prior-hour change, stress and lagged drag work.
    normalized = q / np.max(abs(q[:start])) if np.any(q[:start]) else q
    pulse = abs(normalized) ** 3
    weight = -np.expm1(-300 * 2 * np.pi / tide_seconds)
    for i in range(1, len(q)):
        pulse[i] = pulse[i - 1] + weight * (pulse[i] - pulse[i - 1])
    dz = np.zeros_like(normalized)
    dz[12:] = normalized[12:] - normalized[:-12]
    x = np.column_stack([normalized, dz, normalized**2, pulse])

    # Learn tidal excursions only, never the between-day level change.
    rows = np.column_stack([x[fit], y])
    blocks = (issue - t) // (25 * 3600)
    sections = []
    for k in np.unique(blocks):
        part = rows[(blocks == k) & (fit >= 12)]
        if len(part) >= 24:
            sections.append(part - part.mean(axis=0))
    if not sections:
        raise ValueError("No block coverage")
    aligned = np.vstack(sections)
    scales = aligned[:, :4].std(axis=0)
    if np.any(scales <= 0):
        raise ValueError("Insufficient tidal variation")
    coefficients, _, rank, _ = np.linalg.lstsq(
        aligned[:, :4] / scales, aligned[:, 4:], rcond=None
    )
    if rank != 4:
        raise ValueError("Nonidentifiable tidal response")
    level = y[recent].mean(axis=0)
    delta = ((x[start:] - x[fit[recent]].mean(axis=0)) / scales) @ coefficients
    if style == "shared":
        delta = delta.mean(axis=1, keepdims=True)
    elif style == "relative":
        if np.any(level <= 0):
            raise ValueError("Undefined depth ratio")
        delta = level * (delta / level).mean(axis=1, keepdims=True)
    elif style != "wake":
        raise ValueError("Unknown depth treatment")
    pred = level + delta
    if not np.isfinite(pred).all() or np.any(pred < 0):
        raise ValueError("Unsupported concentration")
    return pred
