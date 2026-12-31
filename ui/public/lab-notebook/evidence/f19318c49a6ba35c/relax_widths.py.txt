"""Estimate fluctuation scales from each station's own past measurements."""

import argparse
import math
from contextlib import closing
from pathlib import Path

import band_lock as original
import numpy as np
from fdmr_runner import baselines, contest

PRIOR = "45f53384a78eeddaf682ae9eaf3a43d3b8f44d3b6a3beef4b2862640fe553f44"
METHODS = (*original.NAMES, "local", "cap", "relax")


def recent(h):
    d = np.diff(h)
    all_changes = d[np.isfinite(d)]
    last = d[:50]
    last = last[np.isfinite(last)]
    if len(last) < 25 or not np.any(all_changes):
        return 1.0
    return math.sqrt(np.mean(last**2) / np.mean(all_changes**2))


def duration(h):
    threshold = np.nanvar(h)
    last = 0
    for lag in range(1, len(h)):
        d = original.deviations(h, lag)
        use = d[np.isfinite(d)]
        if len(use) < 100:
            continue
        last = lag
        if np.mean(use**2) >= threshold:
            break
    return last


def widths(base, residual, lag, ratio, tau):
    if not (lag > 0 and tau > 0 and ratio >= 0):
        raise ValueError("bad time scale")
    local = residual * (1 + (ratio - 1) * math.exp(-lag / 50))
    # Match the static and short-interval widths equally at the local time scale.
    mix = lag / (tau + lag)
    return [local, min(local, base), local * (1 - mix) + base * mix]


def proposals(t, x, issue, targets):
    previous = original.estimate(t, x, issue, targets)
    if not previous:
        return {}
    coeff = baselines.fit_tide(t, x, issue)
    stripped = x - baselines.harmonics(t - issue)[:, 1:] @ coeff[0][1:]
    h = original.bins(t, stripped)
    ratio = recent(h)
    tau = duration(h)
    result = {}
    assert tau > 0
    for target, (fixed, change, residual, count) in previous.items():
        lag = float(target - t[-1]) / original.H
        trial = widths(fixed, residual, lag, ratio, tau)
        result[target] = [fixed, change, residual, *trial, ratio, tau, count]
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("ledger", "forecast", "first", "dest"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    assert original.digest(a.forecast) == original.PIN
    assert original.digest(a.first / "widths.jsonl") == PRIOR
    with closing(contest._read_only(a.ledger)) as db:
        rows = list(original.lock(db, a.forecast, estimator=proposals))
    a.dest.mkdir(mode=0o700)
    # Regenerate every previous band before freezing the new ones.
    controls = [
        {**r, "widths": {t: [*v[:3], v[-1]] for t, v in r["widths"].items()}}
        for r in rows
    ]
    original.dump(a.dest / "controls.jsonl", controls)
    assert original.digest(a.dest / "controls.jsonl") == PRIOR
    original.dump(a.dest / "widths.jsonl", rows)
    metrics = [
        {
            "site": r["site"],
            "quantity": r["quantity"],
            "issue": r["issue"],
            "ratio": v[-3],
            "duration_hours": v[-2],
        }
        for r in rows
        if r["widths"]
        for v in [next(iter(r["widths"].values()))]
    ]
    original.dump(a.dest / "scales.jsonl", metrics)
    receipt = {
        "prior": PRIOR,
        "widths": original.digest(a.dest / "widths.jsonl"),
        "scales": original.digest(a.dest / "scales.jsonl"),
        "starts": len(metrics),
    }
    original.dump(a.dest / "receipt.json", [receipt])
    print(receipt)


if __name__ == "__main__":
    main()
