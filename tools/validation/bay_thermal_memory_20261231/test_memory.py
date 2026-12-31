"""Prevent a late or revised observation from being used for past issue input."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_thermal_memory_20261231 import memory as m  # noqa: E402


def test_prior_only():
    s = m.score.Sample(100, 1, 120, 120, 0.4, 12)
    old = m.score.Offer(100, 90, (), [s])
    new = m.score.Offer(110, 100, (), [s._replace(error=1)])
    assert not m.eligible([old], 120, {120: (12, 120)})
    assert not m.eligible([old], 150, {120: (12, 151)})
    assert not m.eligible([old], 150, {120: (11, 125)})
    assert m.eligible([new, old], 150, {120: (12, 125)}) == new.samples


def test_rank_and_sign():
    cutoff = 9 * m.DAY
    samples = [m.score.Sample(0, 1, t, t, 1, 10)
               for t in range(cutoff - 6 * m.DAY, cutoff, m.HOUR)]
    shift = m.adjustments(samples, cutoff, [cutoff + m.HOUR])[0]
    assert shift[0] == 0 and 0 < shift[1] < 1 and m.np.allclose(shift[2:], 1)
    assert m.adjustments(samples[:47], cutoff, [cutoff + m.HOUR]) is None
