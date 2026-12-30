"""Compound sections with positive strip widths and a single specific resistance."""

from dataclasses import dataclass
import numpy as np
from strips import Section


@dataclass(frozen=True)
class Conveyance:
    section: Section
    exponent: float
    scale: float

    def __post_init__(self):
        if (
            not 1.0 <= self.exponent <= 2.0
            or not np.isfinite(self.scale)
            or self.scale <= 0.0
            or len(self.section.heights) < 1
            or not np.all(np.diff(np.r_[0.0, self.section.widths]) > 0.0)
        ):
            raise ValueError("Invalid resistance or section")

    def shares(self, stage):
        if not np.isfinite(stage):
            raise ValueError("Expected finite stage")
        b = np.diff(np.r_[0.0, self.section.widths])
        return (
            self.scale
            * b
            * np.power(np.maximum(stage - self.section.heights, 0.0), self.exponent)
        )

    def flow(self, stage):
        return float(self.shares(stage).sum())

    def level(self, q):
        if q < 0.0 or not np.isfinite(q):
            raise ValueError("Require nonnegative forward flow")
        lo = float(self.section.heights[0])
        if q == 0.0:
            return lo
        hi = float(
            self.section.heights[-1]
            + (q / (self.scale * self.section.widths[-1])) ** (1 / self.exponent)
        )
        if not np.isfinite(hi):
            raise ValueError("Unrepresentable discharge")
        for _ in range(64):
            m = (lo + hi) * 0.5
            if self.flow(m) < q:
                lo = m
            else:
                hi = m
        z = (lo + hi) * 0.5
        if abs(self.flow(z) - q) > max(1.0, q) * 1.0e-10:
            raise ValueError("Discharge beyond supported precision")
        return z

    @classmethod
    def fit(cls, section, stage, q, exponent):
        trial = cls(section, exponent, 1.0)
        conductance = np.array([trial.flow(t) for t in stage])
        if (
            conductance.min() <= 0
            or q.shape != conductance.shape
            or not np.all(q > 0.0)
            or not np.isfinite(q).all()
        ):
            raise ValueError(
                "Positive section support required for each positive observation"
            )
        return cls(section, exponent, float(np.median(q / conductance)))


def tests():
    first = Section.build([1.0, 2.0, 3.0], [1.0, 2.0, 3.0])
    split = Section.build([15.0, 15.0, 16.0, 17.0], [0.7, 0.3, 2.0, 3.0])
    count = 0
    for expo in (1.0, 1.5, 5.0 / 3.0):
        x, y = (Conveyance(s, expo, 0.37) for s in (first, split))
        for height in np.linspace(1.0, 11.0, 201):
            q = x.flow(height)
            assert abs(x.level(q) - height) < 1.0e-10
            assert abs(y.level(q) - height - 14.0) < 1.0e-10
            assert abs(q - y.flow(height + 14)) < 1.0e-10
            count += 1
        assert x.level(0.0) == 1.0 and x.flow(-1.0) == 0.0
        assert x.shares(2.0)[1:].sum() == 0.0
    for call in [
        lambda: x.level(-1.0),
        lambda: x.level(np.inf),
        lambda: x.shares(np.nan),
        lambda: Conveyance(first, 1.0, -1.0),
    ]:
        try:
            call()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid flow accepted")
    return dict(
        levels=count, translated=True, split=True, threshold=True, dry=True, rejected=4
    )
