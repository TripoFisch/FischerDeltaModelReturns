"""Compare independent initial-state forecasts with corrections to an issued hydrograph."""

import numpy as np
from fdmr_runner import forecast

from gridley_history import TARGET, change
from gridley_issued import product
from gridley_metrics import scalar
from gridley_release import baseline, catchment

SOURCES = ("det", "mean", "median")
FIXED = ("raw", "joined", "hold", "decay7", "gate6", "blend6")
HORIZON = len(TARGET)


def raw(group, tag, source, station="GRIC1"):
    if source not in SOURCES:
        raise ValueError(source)
    kind = "det" if source == "det" else "ensemble"
    x = product(group, tag, kind, station)
    h = np.median(x, axis=1) if source == "median" else np.mean(x, axis=1)
    # Stop at the first missing member or missing hour. Preserve any
    # later rows in the acquisition audit, never bridge them in comparisons.
    gaps = np.flatnonzero(~np.isfinite(h))
    if len(gaps):
        h[gaps[0] :] = np.nan
    return h


def joined(path, q):
    args = [scalar(v) for v in path]
    out, stop = forecast.extend([scalar(q)], args, 0, len(path), 24)
    result = np.array(out[1:], dtype=float)
    if stop is not None:
        fill = path[1 : stop + 1] + (q - path[0]) * np.maximum(
            0.0, 1.0 - TARGET[:stop] / 24.0
        )
        np.testing.assert_allclose(
            np.maximum(fill, 0.0), result[:stop], atol=1.0e-9, rtol=0.0
        )
    return result


def scheduled(path, n, threshold):
    # Use only neighboring values within this single issued trajectory.
    # A gate step persists until a subsequent block crosses the same rule.
    out = np.full(HORIZON, np.nan)
    last = path[0]
    for i in range(0, HORIZON, n):
        v = path[1 + i : 1 + i + n]
        m = int(np.isfinite(v).sum())
        if m == 0:
            break
        if m == n:
            target = float(np.median(v))
            if not threshold or change(last, target, threshold) != 0:
                last = target
        out[i : i + m] = last - path[0]
    return out


def managed(path, hist, d):
    if not np.isfinite(path[0]):
        return {}
    q, age = hist.last("GRL20")
    free = catchment(hist, d)
    base = baseline(hist)
    a = path[0]
    x = path[1:]
    present = np.isfinite(x)
    join = joined(path, q)
    shift = q - a
    out = {
        "raw": x,
        "joined": join,
        **base,
        "offset": x + shift,
        "proportional": x * q / a if a > 0 else np.full(HORIZON, np.nan),
        "release_offset": x - a + free["recent"],
        "release_only": free["release_only"],
    }
    for days in (1, 3, 7, 14):
        out[f"decay{days}"] = x + shift * np.exp(-TARGET / (days * 24.0))
    for chunk in (3, 6):
        for strength, label in [(1.0, "gate"), (0.5, "half"), (0.0, "continuous")]:
            delta = scheduled(path, chunk, strength)
            out[label + str(chunk)] = q + delta
            if strength == 1.0:
                out[f"blend{chunk}"] = 0.5 * (q + delta + join)
                out[f"release_gate{chunk}"] = free["recent"] + delta
    last = hist.value("THA85", 3)
    for name, start in (("upstream", last), ("agency", a), ("half", 0.5 * (a + last))):
        # The freshness experiment is separate from the original controls.
        use = start if age is None or age > 24 else q
        out["fresh_" + name] = joined(path, use)
    return {
        k: np.where(present, np.maximum(value, 0.0), np.nan) for k, value in out.items()
    }


def free_predictions(hist, d):
    return baseline(hist) | catchment(hist, d)
