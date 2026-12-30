"""Flow advisory for one quarter-hour series in m³/s. No storage or input correction.

Use one ReviewStream per station. Pass every whole effective receipt batch once.
A report is emitted only for a new latest measurement, never retroactively.
The returned value is always the observation as supplied, including warnings.
"""

from __future__ import annotations

import itertools
from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import median

STEP = 900
SLOTS = 416
TIDAL_SHIFTS = (99, 199, 298, 397)


@dataclass(frozen=True)
class Review:
    measured_at: int
    available_at: int
    reading: float
    reference: float | None = None
    tolerance: float | None = None
    alternative: float | None = None
    coherent: bool = False

    @property
    def age_seconds(self) -> int:
        return self.available_at - self.measured_at

    @property
    def supported(self) -> bool:
        return self.reference is not None and self.tolerance is not None

    def check(self, value: float) -> bool:
        """Evaluate one value against frozen evidence without changing later history."""
        if not isfinite(value):
            raise ValueError("Finite discharge required")
        if self.reference is None or self.tolerance is None:
            return False
        if abs(value - self.reference) <= self.tolerance:
            return False
        return (
            self.alternative is None or abs(value - self.alternative) > self.tolerance
        )

    @property
    def status(self) -> str:
        if not self.supported:
            return "insufficient_history"
        return "review" if self.check(self.reading) else "unflagged"


def _scale(values: list[float]) -> float:
    a = sorted(values)
    pos = 0.9 * (len(a) - 1)
    lo = int(pos)
    return a[lo] + (pos - lo) * (a[min(lo + 1, len(a) - 1)] - a[lo])


def _recent(q: dict[int, float], index: int) -> float | None:
    for k in range(index, index - 5, -1):
        if k in q:
            return q[k]
    return None


def _coherent(q: dict[int, float], end: int) -> bool:
    """Check common coverage and movement at two tidal and two ordinary lags."""
    x = []
    y = [[] for _ in range(4)]
    level = []
    old = [_recent(q, end - 4 - lag) for lag in (0, 99, 199, 96, 192)]
    for gap in range(16, 101, 12):
        older = [_recent(q, end - gap - lag) for lag in (0, 99, 199, 96, 192)]
        if None not in old and None not in older:
            level.append(abs(old[0]))
            x.append(old[0] - older[0])
            for j in range(4):
                y[j].append(old[j + 1] - older[j + 1])
        old = older
    n = len(x)
    if n < 6 or min(x) >= 0 or max(x) <= 0:
        return False
    square = sum(v * v for v in x)
    rms = sqrt(square / n)
    if rms < 0.25 or rms <= 0.1 * sum(level) / n:
        return False
    c = [
        2
        * sum(a * b for a, b in zip(x, z, strict=True))
        / (square + sum(b * b for b in z))
        for z in y
    ]
    return min(c[:2]) > 0.5 and c[0] + c[1] > c[2] + c[3]


def _report(q: dict[int, float], end: int, now: int) -> Review:
    stamp = end * STEP
    reading = q[end]
    history = [k for k in range(end - 96, end) if k in q]
    if len(history) < 12 or end - history[-1] > 8:
        return Review(stamp, now, reading)
    jumps = [abs(q[j] - q[i]) for i, j in itertools.pairwise(history) if j - i <= 8]
    if len(jumps) < 6:
        return Review(stamp, now, reading)
    magnitude = _scale([abs(q[k]) for k in history])
    motion = _scale(jumps)
    old = history[-1]
    previous = q[old]
    if _coherent(q, end):
        changes = []
        for lag in TIDAL_SHIFTS:
            previous_phase = _recent(q, old - lag)
            recent_phase = _recent(q, end - lag)
            if recent_phase is not None and previous_phase is not None:
                changes.append(recent_phase - previous_phase)
        if len(changes) >= 2:
            expected = previous + median(changes)
            threshold = max(0.25, 0.2 * max(abs(previous), abs(expected)), 2 * motion)
            return Review(stamp, now, reading, expected, threshold, coherent=True)
    bound = 0.2 * magnitude
    slope = previous - q.get(2 * old - end, previous)
    trend = previous + min(bound, max(-bound, slope))
    return Review(stamp, now, reading, previous, max(0.25, bound, 8 * motion), trend)


class ReviewStream:
    """Keep 104 hours of internal quarter slots relative to the latest observation."""

    def __init__(self):
        self._last: int | None = None
        self._available: int | None = None
        self._q: dict[int, float] = {}

    @property
    def size(self) -> int:
        return len(self._q)

    def accept(
        self, available_at: int, observations: Iterable[tuple[int, float]]
    ) -> Review | None:
        """UTC integer seconds. A same-time batch must be submitted together."""
        if (
            type(available_at) is not int
            or self._available is not None
            and available_at <= self._available
        ):
            raise ValueError("Require increasing receipt times")
        batch = {}
        for t, value in observations:
            if type(t) is not int or t % STEP or t > available_at:
                raise ValueError("Invalid measurement clock")
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not isfinite(value)
            ):
                raise ValueError("Invalid discharge")
            k = t // STEP
            if k in batch:
                raise ValueError("Duplicate measurement within batch")
            batch[k] = float(value)
        if not batch:
            raise ValueError("Empty batch")
        candidate = max(batch)
        old = self._last
        end = candidate if old is None else max(candidate, old)
        if old is not None and end > old:
            if end - old >= SLOTS:
                self._q.clear()
            else:
                for expired in range(old - SLOTS + 1, end - SLOTS + 1):
                    self._q.pop(expired, None)
        self._q.update((key, v) for key, v in batch.items() if end - key < SLOTS)
        self._available = available_at
        self._last = end
        return _report(self._q, end, available_at) if end != old else None
