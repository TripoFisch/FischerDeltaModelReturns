"""Separate chronological packet review for one gauge. No persistent I/O.

The caller provides a whole, single-receipt packet at once. Each report refers
to measurements known at that receipt. An older review must never be inserted
as a new current decision, even if it carries a warning.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from river_review import SLOTS, STEP, Review, ReviewStream, _report

CAPACITY = 2 * SLOTS


@dataclass(frozen=True)
class Packet:
    current: Review | None
    historical: tuple[Review, ...]
    outside_retention: tuple[int, ...]


class PacketStream:
    """Preserve the existing latest decision and hold an independent audit trail."""

    def __init__(self):
        self._live = ReviewStream()
        self._end: int | None = None
        self._q: dict[int, float] = {}

    @property
    def size(self) -> int:
        return len(self._q)

    def accept(self, at: int, observations: Iterable[tuple[int, float]]) -> Packet:
        items = list(observations)
        # The reference stream validates the whole batch before advancing.
        live = self._live.accept(at, items)
        old = self._end
        out = []
        skipped = []
        for stamp, value in sorted(items):
            k = stamp // STEP
            if old is not None and k <= old - CAPACITY:
                skipped.append(stamp)
                continue
            self._q[k] = float(value)
            if live is not None and stamp == live.measured_at:
                continue
            # The full prior window may no longer be available for late revisions.
            if old is not None and k < old - SLOTS:
                skipped.append(stamp)
                continue
            out.append(_report(self._q, k, at))
        if live is not None:
            end = live.measured_at // STEP
            self._end = end
            if old is None or end - old >= CAPACITY:
                self._q = {k: v for k, v in self._q.items() if k > end - CAPACITY}
            else:
                for expired in range(old - CAPACITY + 1, end - CAPACITY + 1):
                    self._q.pop(expired, None)
        return Packet(live, tuple(out), tuple(skipped))
