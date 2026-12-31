"""Replay initial adjustment weights without changing any submitted prediction."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools.validation.bay_issued_memory_20261231 import issued as base


def excursion(track, target):
    """Maximum change in a complete rolling mean, in units of the initial range."""
    times = np.array(sorted(t for t in track if t <= target))
    if len(times) < 25:
        return 0.
    hrs = np.arange(times[0], target+1, base.HOUR)
    values = np.interp(hrs, times, [track[t] for t in times])
    span = np.ptp(values[:25])
    if span == 0:
        return np.inf
    mean = np.convolve(values, np.ones(25)/25, mode="valid")
    return float(np.max(np.abs(mean-mean[0]))/span)


def update(track, target, cycle, signals):
    y = signals["issued"]
    local, regional = signals["local"]-y, signals["distance"]-y
    initial = np.array([track[t] for t in sorted(track)[:25]])
    var = float(np.var(initial))
    fade = np.exp(-(target-cycle)/(base.HOUR*24.8412))
    change = 0. if np.ptp(initial)==0 else np.exp(-excursion(track, target))
    shared = np.sign(local)*min(abs(local),abs(regional)) if local*regional > 0 else 0.
    weight = var/(var+(local-regional)**2) if var > 0 else 0.
    return dict(clock=y+local*fade, renewal=y+local*change,
                shared=y+shared*fade, agreement=y+local*weight*fade)


def replay(store, cycle, fn=None):
    audit = Counter()
    return base.report(list(base.sample_rows(store, cycle, audit, adjust=fn)), audit)


def main(store, cycle, out):
    control = json.loads((HERE.parent/"bay_issued_memory_20261231/results.json").read_bytes())
    if replay(store, cycle) != control:
        raise ValueError("Original release, donors or support changed")
    result = replay(store, cycle, update)
    for k, v in control["stats"].items():
        assert result["stats"][k]["counts"] == v["counts"]
        assert all(result["stats"][k]["rmse"][m] == val for m,val in v["rmse"].items())
    out.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
