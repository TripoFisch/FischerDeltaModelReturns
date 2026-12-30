"""One-sided station-local diagnostics. Later outcomes never enter choose()."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from frontier import STEP, Fronts, Panel, sequence

RULES = ("ratio", "envelope", "motion")
LATENCIES = {"surviving": None, "uniform_15m": STEP}
GROUPS = ("usgs_transfer", "cdec", "bypass", "vernalis")


@dataclass(frozen=True)
class Decision:
    front: Fronts
    value: np.ndarray
    previous: np.ndarray
    retained: np.ndarray
    history: np.ndarray
    scale: np.ndarray
    motion: np.ndarray
    eligible: dict
    flags: dict


def group_of(p):
    if p.site == "11303500":
        return "vernalis"
    return "usgs_transfer" if p.family == "usgs" else p.family


def percentile(q, good, f=0.9):
    """Linear empirical percentile on finite values at a given cutoff."""
    if not 0 <= f <= 1:
        raise ValueError("Percentile")
    n = good.sum(axis=1)
    a = np.sort(np.where(good, q, np.inf), axis=1)
    u = (n - 1).clip(min=0) * f
    lo = np.floor(u).astype(int)
    hi = np.ceil(u).astype(int)
    rows = np.arange(len(n))
    x = np.where(n > 0, a[rows, lo], np.nan)
    y = np.where(n > 0, a[rows, hi], np.nan)
    return x + (u - lo) * (y - x), n


def choose(p: Panel, delay=None):
    """See at most 24 hours of history available at the corresponding receipt."""
    z = sequence(p, delay)
    now = p.x[z.index]
    prev = np.where(z.before >= 0, p.x[z.before], np.nan)
    retained = (z.before >= 0) & (z.index - z.before <= 8)
    idx = z.index[:, None] + np.arange(-96, 0)[None, :]
    inside = (idx >= 0) & (z.available[np.maximum(idx, 0)] <= z.receipt[:, None])
    q = p.x[np.maximum(idx, 0)]
    scale, count = percentile(abs(q), inside)
    if not np.array_equal(count, z.samples):
        raise ValueError("Mismatched past support")
    # Track the most recent earlier available time separately for each row.
    pos = np.arange(96)[None, :]
    prior = np.maximum.accumulate(np.where(inside, pos, -1), axis=1)[:, :-1]
    good = inside[:, 1:] & (prior >= 0) & ((pos[:, 1:] - prior) <= 8)
    diff = abs(q[:, 1:] - np.take_along_axis(q, np.maximum(0, prior), axis=1))
    physical, changes = percentile(diff, good)
    history = retained & (count >= 12)
    eligible = {
        "ratio": retained,
        "envelope": history,
        "motion": history & (changes >= 6),
    }
    jump = abs(now - prev)
    limits = {
        "ratio": 2 * abs(prev),
        "envelope": 2 * np.maximum(abs(prev), scale),
        "motion": np.maximum(0.5 * scale, 6 * physical),
    }
    flags = {k: eligible[k] & (jump > np.maximum(5.0, v)) for k, v in limits.items()}
    return Decision(z, now, prev, retained, history, scale, physical, eligible, flags)


def followup(p, d):
    """Score confirmation evidence only after all one-sided decisions have been frozen."""
    z = d.front
    next_pos = np.arange(len(z.index)) + 1
    j = np.minimum(next_pos, len(z.index) - 1)
    wait = z.receipt[j] - z.receipt
    good = (next_pos < len(z.index)) & (wait <= 7200) & (z.index[j] - z.index <= 8)
    future = d.value[j]
    tol = abs(d.value - d.previous) * 0.25
    old = good & (abs(future - d.previous) <= tol)
    new = good & (abs(future - d.value) <= tol)
    label = np.where(
        ~good, "unknown", np.where(old, "returned", np.where(new, "sustained", "other"))
    )
    return label, wait


def measures(p, d, hours):
    """Future measured values on a fixed verification horizon, excluding missing targets."""
    z = d.front
    n = hours * 4
    first = (z.receipt - p.base) // STEP + 1
    idx = first[:, None] + np.arange(n)[None, :]
    target = np.where(idx < len(p.x), p.x[np.minimum(idx, len(p.x) - 1)], np.nan)
    count = np.isfinite(target).sum(axis=1)
    enough = count >= (hours if p.site == "THA" else 3 * hours)
    ok = (z.receipt + hours * 3600 <= p.end) & enough
    sums = {}
    for name, y in (("raw", d.value), ("prior", d.previous)):
        err = y[:, None] - target
        sums[name] = {
            "ss": np.nansum(err * err, axis=1),
            "absolute": np.nansum(abs(err), axis=1),
        }
    return {"eligibility": ok, "count": count, **sums}


def tallies(m, flags, want_prior):
    use = m["eligibility"] & flags
    count = int(m["count"][use].sum())
    ans = {"decisions": int(use.sum()), "targets": count}
    for k in ("raw", "prior") if want_prior else ("raw",):
        ans[k + "_ss"] = float(m[k]["ss"][use].sum())
        ans[k + "_abs"] = float(m[k]["absolute"][use].sum())
    if want_prior and use.any():
        ans["prior_improved"] = int(np.sum(m["prior"]["ss"][use] < m["raw"]["ss"][use]))
        ans["prior_harmed"] = int(np.sum(m["prior"]["ss"][use] > m["raw"]["ss"][use]))
    return ans


def merge(rows):
    result = {}
    if not rows:
        return result
    for key in set().union(*[r.keys() for r in rows]):
        values = [r[key] for r in rows if key in r]
        result[key] = merge(values) if isinstance(values[0], dict) else sum(values)
    return dict(sorted(result.items()))


def scored(row):
    if not isinstance(row, dict):
        return row
    if "targets" in row:
        obj = dict(row)
        n = row["targets"]
        for k in ("raw", "prior"):
            if k + "_ss" in row:
                obj[k + "_rmse"] = np.sqrt(row[k + "_ss"] / n) if n else None
                obj[k + "_mae"] = row[k + "_abs"] / n if n else None
        return obj
    return {k: scored(v) for k, v in row.items()}
