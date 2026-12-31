"""Exploratory feasibility bounds. They make no timing or predictive claim."""

import argparse
import json
from pathlib import Path

import numpy as np

from excursion import ROOT, WINDOWS, events, load_window
from front import emit
from retrieve import FINAL_WINDOWS

ALLOWANCES = {
    "exact": (0.0, 0.0),
    "absolute5": (5.0, 0.0),
    "relative2": (0.0, 0.02),
    "relative5": (0.0, 0.05),
}
MODES = ["current", "whole_tide", "prior_12.5h", "prior_25h", "both_25h"]
SPLITS = {"fit": WINDOWS[:2], "later": WINDOWS[2:], "final": list(FINAL_WINDOWS)}


def gaps(up, down, mode, prior_up, prior_down, allowance):
    """Give both target and sources the benefit of the allowance."""
    if mode not in MODES:
        raise ValueError("unknown assumption")
    seeds = [down[0]]
    if mode in MODES[2:]:
        n = 50 if mode == "prior_12.5h" else 100
        if len(prior_up) < n or (mode == "both_25h" and len(prior_down) < n):
            raise ValueError("missing history")
        seeds.extend(prior_up[-n:])
        if mode == "both_25h":
            seeds.extend(prior_down[-n:])
    if (
        len(down) != len(up)
        or len(up) < 2
        or any(not np.isfinite(v).all() for v in [seeds, up, down])
    ):
        raise ValueError("complete readings required")
    low = np.minimum(np.minimum.accumulate(up)[1:], min(seeds))
    high = np.maximum(np.maximum.accumulate(up)[1:], max(seeds))
    if mode == "whole_tide":
        low[:] = low[-1]
        high[:] = high[-1]
    absolute, relative = ALLOWANCES[allowance]
    excess = np.maximum(
        0.0, down[1:] * (1 - relative) - high * (1 + relative) - 2 * absolute
    )
    deficit = np.maximum(
        0.0, low * (1 - relative) - down[1:] * (1 + relative) - 2 * absolute
    )
    return excess, deficit


def reduction(e, start_up, start_down, mode, allowance, matched):
    high, low = gaps(
        e.data["up"], e.data["down"], mode, start_up, start_down, allowance
    )
    above = high > 0.0
    return {
        "period": e.period,
        "first": e.first,
        "mode": mode,
        "allowance": allowance,
        "paired": matched,
        "count": len(high),
        "high": int(above.sum()),
        "low": int((low > 0.0).sum()),
        "largest_high": float(high.max()),
        "largest_low": float(low.max()),
        "high_run": bool(np.any(above[:-2] & above[1:-1] & above[2:])),
        "mse": float(np.mean((high + low) ** 2)),
    }


def summarize(records):
    summary = []
    for label, periods in (
        {**{p: [p] for p in WINDOWS + list(FINAL_WINDOWS)}, **SPLITS}
    ).items():
        for matched in (False, True):
            for mode in MODES if matched else MODES[:2]:
                for allowance in ALLOWANCES:
                    subset = [
                        r
                        for r in records
                        if r["mode"] == mode
                        and r["allowance"] == allowance
                        and r["period"] in periods
                        and (not matched or r["paired"])
                    ]
                    if not subset:
                        continue
                    summary.append(
                        {
                            "sample": label,
                            "support": "paired" if matched else "all",
                            "assumption": mode,
                            "allowance": allowance,
                            "events": len(subset),
                            "readings": sum(r["count"] for r in subset),
                            "high_events": sum(r["high"] > 0 for r in subset),
                            "low_events": sum(r["low"] > 0 for r in subset),
                            "three_successive_high": sum(r["high_run"] for r in subset),
                            "high_readings": sum(r["high"] for r in subset),
                            "low_readings": sum(r["low"] for r in subset),
                            "max_high": max(r["largest_high"] for r in subset),
                            "max_low": max(r["largest_low"] for r in subset),
                            "rms_outside": float(
                                np.sqrt(np.mean([r["mse"] for r in subset]))
                            ),
                        }
                    )
    return summary


def bound(folder, output):
    meta = json.loads((ROOT / "sources.json").read_bytes())
    records = []
    for period, days in {**dict.fromkeys(WINDOWS, 14), **FINAL_WINDOWS}.items():
        if period not in meta:
            continue
        a, _ = load_window(folder / (period + ".rdb"), period, meta[period], days)
        for k in ("un", "us"):
            a[k] *= -1
        chosen, _ = events(period, a)
        for e in chosen:
            start = max(0, e.first - 100)
            past = [a[k][start : e.first] for k in ("up", "down")]
            ok = bool(e.first >= 100 and np.isfinite(past).all())
            for mode in MODES if ok else MODES[:2]:
                for allowance in ALLOWANCES:
                    records.append(reduction(e, *past, mode, allowance, ok))
    output.mkdir(exist_ok=False)
    emit(output / "envelope.csv", summarize(records))
    emit(
        output / "envelope-events.csv",
        [r for r in records if r["mode"] == "current" and r["allowance"] == "exact"],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("folder", "output"):
        p.add_argument(k, type=Path)
    bound(**vars(p.parse_args()))
