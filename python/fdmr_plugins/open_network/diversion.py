"""A dated lateral hydrograph, integrated as a volume on each model step."""

import csv
from datetime import datetime
from math import isfinite

import numpy as np

CFS = 0.3048**3  # cubic metres per cubic foot, from the exact international foot


def series(path):
    """Read changes in discharge. A final zero ends the event explicitly."""
    times, rates = [], []
    with path.open(encoding="utf8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["time_utc", "discharge_cfs"]:
            raise ValueError("expected time_utc,discharge_cfs")
        for row in reader:
            t = datetime.fromisoformat(row["time_utc"])
            q = float(row["discharge_cfs"]) * CFS
            if (
                t.tzinfo is None
                or t.utcoffset().total_seconds() != 0
                or not isfinite(q)
                or q < 0
            ):
                raise ValueError("expected UTC and nonnegative diversion flow")
            times.append(t.timestamp())
            rates.append(q)
    if len(times) < 2 or rates[-1] != 0 or not np.all(np.diff(times) > 0):
        raise ValueError("expected increasing timestamps ending in zero discharge")
    return np.array(times), np.array(rates)


def route(changes, rates, times, lag_h):
    """Translate the event without losing water, even across a partial step.

    Return the instantaneous initial flow and step means. The rate changes
    already specify the timing of gate operations, so interpolating between
    rates would start the diversion before the first gate opens.
    """
    if not isfinite(lag_h) or lag_h < 0:
        raise ValueError("diversion travel time must be nonnegative")
    times = np.asarray(times) - lag_h * 3600
    volume = np.r_[0, np.cumsum(np.diff(changes) * rates[:-1])]
    cumulative = np.interp(times, changes, volume)
    initial = (
        rates[np.searchsorted(changes, times[0], side="right") - 1]
        if times[0] >= changes[0]
        else 0.0
    )
    return float(initial), np.diff(cumulative) / np.diff(times)
