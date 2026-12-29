"""Compute each daily peak from launch-side histories and fixed earlier forecasts."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

CANDIDATES = (
    "blend",
    "last_cycle",
    "three_cycle",
    "seven_cycle",
    "drifting",
    "pointwise",
    "aligned",
    "harmonic",
    "rms",
    "range",
    "flow",
    "combined",
)
CONTROLS = ("latest", "week", "last_high", "three_high", "daily", "earlier")


def window(a):
    return sliding_window_view(a, 7, axis=-1)


def week(a):
    return window(a).mean(-1)


def daily(x, h):
    days = x["hourly"][:, :, -7:]
    complete = np.isfinite(days).all((-2, -1))
    ready = h["ready"] & complete
    # Fill only outside the supported domain. All returned estimates there are NaN.
    d = np.where(ready[..., None, None], days, 0.0)
    peak = d.max(-1)
    anomaly = d - d.mean(-1, keepdims=True)
    amp = anomaly.max(-1)
    assert (amp >= -1e-10).all()
    p = h["t_branch_blend"]
    np.testing.assert_allclose(
        h["hour_cycle_branch_blend"].mean(-1), p, atol=1e-10, rtol=0
    )

    def spread(v):
        return np.broadcast_to(v[..., None], p.shape)

    pred = {
        "latest": h["hour_raw"].max(-1),
        "week": spread(peak.mean(-1)),
        "last_high": spread(peak[..., -1]),
        "three_high": spread(np.median(peak[..., -3:], -1)),
        "daily": p,
        "earlier": h["hour_harmonic"].max(-1),
        "blend": h["hour_cycle_branch_blend"].max(-1),
    }
    median = np.median(amp[..., -3:], -1)
    drift = median - np.median(amp[..., -6:-3], -1)
    short = median[..., None] + np.clip(drift[..., None], -0.5, 0.5) * np.exp(
        -np.arange(1, 15) / 3.0
    )
    pulse = {
        "last_cycle": spread(amp[..., -1]),
        "three_cycle": spread(median),
        "seven_cycle": spread(np.median(amp, -1)),
        "drifting": np.maximum(0, short),
    }

    # Rotating all peaks to the same clock phase has a simple invariant. The
    # maximum of the aligned average must equal the average of daily maxima.
    peak_hour = np.argmax(anomaly, -1)
    ix = (np.arange(24) + peak_hour[..., None]) % 24
    phases = np.take_along_axis(anomaly, ix, axis=-1)
    aligned = phases.mean(-2)
    np.testing.assert_allclose(aligned.max(-1), amp.mean(-1), atol=1e-10)
    simple = anomaly.mean(-2)
    phase = np.arange(24) * 2 * np.pi / 24
    basis = np.stack(
        [np.cos(phase), np.sin(phase), np.cos(2 * phase), np.sin(2 * phase)], 0
    )
    harmonic = simple @ basis.T @ basis / 12.0
    cycles = {
        "pointwise": simple.max(-1),
        "aligned": aligned.max(-1),
        "harmonic": harmonic.max(-1),
        "rms": np.sqrt(2 * np.mean(anomaly**2, axis=(-2, -1))),
    }
    pulse.update({k: spread(v) for k, v in cycles.items()})
    # Three GEFS samples per day. Their range is a proxy, never the actual air high.
    ranges = np.maximum(3, np.ptp(x["met"], axis=2))
    air = np.sqrt(ranges[:, 1:] / ranges[:, :1]).clip(0.65, 1.4)[:, None]
    qsite = [0, 0, 0, 1, 1, 2, 2, 3, 2]
    q0 = x["history"][:, 8:, -1][:, qsite, None]
    q1 = h["flow_prior"][:, qsite]
    ok = np.isfinite(q0) & np.isfinite(q1) & (q0 > 0) & (q1 > 0)
    ok[:, 8] = False
    factor = np.sqrt(np.where(ok, q0, 1.0) / np.where(ok, q1, 1.0)).clip(0.8, 1.2)
    pulse.update(
        {
            "range": spread(median) * air,
            "flow": spread(median) * factor,
            "combined": spread(median) * (air * factor).clip(0.65, 1.4),
        }
    )
    for k, v in pulse.items():
        pred[k] = p + v
    assert set(pred) == set(CANDIDATES + CONTROLS)
    rows = {k: np.where(ready[..., None], v, np.nan) for k, v in pred.items()}
    diag = {
        "ready": ready,
        "flow_fraction": ok.mean(-1),
        "resultant": abs(np.exp(1j * peak_hour * 2 * np.pi / 24).mean(-1)),
        "phase_loss": cycles["aligned"] - cycles["pointwise"],
        "peak_sd": amp.std(-1),
    }
    return rows, diag


def measured(z, variant="complete"):
    t = z["hourly"]
    minimum = 23 if variant == "partial" else 24
    ok = np.isfinite(t).sum(-1) >= minimum
    if variant == "clean":
        ok &= z["clean"]
    v = np.where(np.isfinite(t), t, -np.inf).max(-1)
    maxima = np.where(ok, v, np.nan)
    return week(maxima)
