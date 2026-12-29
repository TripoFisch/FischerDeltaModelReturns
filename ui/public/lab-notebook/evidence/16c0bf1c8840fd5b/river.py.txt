"""Separate slowly varying drift and unresolved background from the compound tide."""

import numpy as np

from engine import TRAIN, N, emit, forecast, good
from sky import project, sky


def methods(y, A):
    ok = good(y)
    v = y.mean(1) if y.ndim > 1 else y
    beta = np.linalg.lstsq(A[:N][ok], v[ok], rcond=None)[0]
    r = v - A[:N] @ beta
    last = float(np.nanmean(r[-100:])) if ok[-100:].sum() >= 50 else 0.0
    days = TRAIN / 24.0
    trend = np.column_stack([np.ones(N), days - 14])
    intercept, slope = np.linalg.lstsq(trend[ok], r[ok], rcond=None)[0]
    taper = 7 * (1 - np.exp(-days / 7.0))
    base = project(y, A)[0]
    out = {"compound": base}
    for name, d in [
        ("flat", np.full(N, last)),
        ("decay", last * np.exp(-days / 3.0)),
        ("drift", intercept + slope * taper),
    ]:
        out[name] = base + (d[:, None] if y.ndim == 2 else d)
    a = np.column_stack([A[:N], days - 14.0])
    q = np.linalg.lstsq(a[ok], y[ok], rcond=None)[0]
    out["joint_hold"] = A[N:] @ q[:-1]
    out["joint_drift"] = np.column_stack([A[N:], taper]) @ q
    return out, {
        "coverage": int(ok[-100:].sum()),
        "last": last,
        "before_issue": intercept,
        "slope_day": slope,
    }


def research(w, k):
    speed, salt, stats = forecast(w, k)
    a = sky(w)[0]["compound"]
    for name, x, y in [("flow", speed, w["flow"]), ("jump", salt, w["jump"])]:
        if x:
            z, stats[name] = methods(y, a)
            x.update(z)
    return speed, salt, stats


if __name__ == "__main__":
    emit("river", research)
