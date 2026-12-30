"""Offline planning and numerical support checks for an issued forecast stream.

Times are integer UTC seconds. Native forecast samples describe either levels at
instants or means over explicit intervals. No extrapolation or implicit holding.
"""

import itertools
import math
from bisect import bisect_left
from dataclasses import dataclass


@dataclass(frozen=True)
class Instant:
    valid: int
    published: int
    value: float


@dataclass(frozen=True)
class Mean:
    start: int
    end: int
    published: int
    value: float


def plan(cycle, issue, span=14 * 86400, stride=10800):
    """Required final cycle step and length of a zero-based hourly extract."""
    if cycle >= issue or min(span, stride) <= 0 or stride % 3600:
        raise ValueError("Invalid forecast duration, spacing or issue clock")
    required = issue + span - cycle
    step = (required + stride - 1) // stride
    final = step * stride
    return {
        "last_hour": final // 3600,
        "hourly_values": 1 + final // 3600,
        "last_valid": cycle + final,
        "overshoot_s": final - required,
    }


def instant(samples, issue, valid, max_spacing=10800):
    """Require timely receipts and immediate neighboring knots for interpolation."""
    if valid <= issue or max_spacing <= 0:
        raise ValueError("Invalid forecast target")
    if any(not isinstance(x, Instant) for x in samples):
        raise TypeError("Need instantaneous samples")
    if any(a.valid >= b.valid for a, b in itertools.pairwise(samples)):
        raise ValueError("Unsorted or duplicated sample time")
    n = bisect_left(samples, valid, key=lambda x: x.valid)
    if n == len(samples):
        return None

    def ready(x):
        return x.published < issue and math.isfinite(x.value)

    b = samples[n]
    if not ready(b):
        return None
    if b.valid == valid:
        return b.value
    if n == 0:
        return None
    a = samples[n - 1]
    if not ready(a) or b.valid - a.valid > max_spacing:
        return None
    return a.value + (b.value - a.value) * ((valid - a.valid) / (b.valid - a.valid))


def aggregate(items, issue, start, end):
    """A duration-weighted mean requires complete, nonoverlapping intervals."""
    if start < issue or end <= start:
        raise ValueError("Invalid target interval")
    cursor = start
    amounts = []
    for v in items:
        if not isinstance(v, Mean):
            raise TypeError("Need interval means")
        if v.end <= v.start:
            raise ValueError("Invalid mean interval")
        if v.end <= start or v.start >= end:
            continue
        if (
            v.start != cursor
            or v.end > end
            or v.published >= issue
            or not math.isfinite(v.value)
        ):
            return None
        cursor = v.end
        amounts.append(v.value * (v.end - v.start))
    return math.fsum(amounts) / (end - start) if cursor == end else None


def list_state(required, receipt, issue, truncated):
    """Classify a listing page. More pages are mandatory for unresolved keys."""
    if not required:
        raise ValueError("Empty set of requested keys")
    if any(receipt[k] >= issue for k in required if k in receipt):
        return "late"
    if set(required) - receipt.keys():
        return "continue" if truncated else "absent"
    return "listed"
