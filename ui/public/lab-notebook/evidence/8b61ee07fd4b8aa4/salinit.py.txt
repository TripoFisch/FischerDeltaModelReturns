"""Evaluate measurement availability at nominal issue, never at the end of a forecast."""

import hashlib
import json
import zlib
from collections import Counter

import numpy as np
from fdmr_runner import baselines
from memory import smooth
from vintage import vintage

H = 3600
DAY = 24 * H
M2 = 12.4206012 * H


def history(db, issue, rec, point, unit):
    site, source, param, pid = point
    current = db.execute(
        "SELECT state FROM baseline_snapshots WHERE cycle=? AND kind='live:ours' AND point=?",
        (issue, pid),
    ).fetchone()
    raw = []
    if current:
        s = json.loads(current[0])
        data = zlib.decompress(bytes.fromhex(s["history_zlib_hex"]))
        assert hashlib.sha256(data).hexdigest() == s["history_sha256"]
        x = json.loads(data)
        assert (
            s["origin"] == issue <= rec == s["captured_at"]
            and s["unit"] == x["unit"] == unit
        )
        raw = x["rows"]
        assert len(raw) == s["history_count"] and all(
            t <= issue and v <= rec for t, _, _, v in raw
        )
    row = {
        "site": site,
        "source": source,
        "param": param,
        "kind": "live:ours",
        "issue": issue,
    }
    audit = Counter()
    ts, x = vintage(db, row, raw, audit)
    return ts, x, audit["rowsRecoveredFromEarlierSnapshots"]


def fit(ts, x, issue, h, model):
    """Harmonic level and bounded slow change in one concentration scale."""
    coefficients = baselines.fit_tide(ts, x, issue)
    if coefficients is None:
        return None
    shape = coefficients[0][1:]
    residue = x - baselines.harmonics(ts - issue)[:, 1:] @ shape
    recent = residue[ts >= issue - 25 * H]
    if (
        len(recent) < 3
        or np.count_nonzero((ts >= issue - 50 * H) & (ts < issue - 25 * H)) < 3
    ):
        return None
    tide = np.median(recent) + baselines.harmonics(h * H)[:, 1:] @ shape
    low, high = np.quantile(x, [0.1, 0.9])
    background = smooth(h, model)
    trend = (background - background[0]) * min(
        1.0, (high - low) / max(1e-8, np.ptp(model))
    )
    wk = ts >= issue - 7 * DAY
    damping = np.clip(np.var(residue[wk]) / max(1e-12, np.var(x[wk])), 0.0, 1.0)
    return tide, trend, damping


def propose(ts, x, issue, h, model):
    if (
        len(ts) != len(x)
        or len(model) != len(h)
        or len(ts)
        and (ts[-1] > issue or np.any(np.diff(ts) <= 0))
    ):
        raise ValueError("invalid history clock")
    if not (
        np.all(np.isfinite(x))
        and np.all(np.isfinite(model))
        and h[0] == 0
        and np.all(np.diff(h) > 0)
        and np.max(np.diff(h)) <= 6
    ):
        return "unsupported trajectory", {}
    if len(ts) < 100:
        return "short history", {}
    if issue - ts[-1] > M2:
        return "stale", {}
    result = fit(ts, x, issue, h, model)
    if result is None:
        return "no fit", {}
    tide, trend, damping = result
    estimators = {
        "tide": np.maximum(tide, 0.0),
        "period": np.maximum(tide + trend, 0.0),
        "damped": np.maximum(tide + damping * trend, 0.0),
        "hold": np.full_like(tide, x[-1]),
    }
    if issue - ts[-1] <= 6 * H:
        estimators["six"] = estimators["period"]
    if np.min(x) > 0 and np.min(model) > 0:
        alt = fit(ts, np.log(x), issue, h, np.log(model))
        if alt is not None:
            a, b, _ = alt
            log = a + b
            if np.all(np.isfinite(log)) and np.max(log) < np.log(np.finfo(float).max):
                estimators["logarithmic"] = np.exp(log)
    return ("fresh" if "six" in estimators else "older"), estimators
