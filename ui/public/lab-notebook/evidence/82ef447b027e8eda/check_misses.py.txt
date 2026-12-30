import numpy as np
from event_misses import describe, inventory
from frontier import STEP, Panel
from warning_clock import choose


def sample(x):
    p = Panel("trial", "demo", "source", 0, 0, x, np.arange(len(x)) * STEP)
    return p, choose(p)


def test_zero_in_gap_does_not_count():
    z = np.r_[np.full(90, 100.0), np.full(15, 10.0), np.nan, np.full(12, -10.0)]
    assert not describe(*sample(z), 103)["crossing_steps_after"]
    z[105] = 0.0
    assert describe(*sample(z), 103)["near_slack"]


def test_low_without_reversal():
    z = np.r_[np.full(90, 100.0), np.full(18, 10.0)]
    q = describe(*sample(z), 98)
    assert q["prior_small"] and not q["near_slack"]


def test_shift_and_return_count():
    z = np.full(250, 35.0)
    z[96] = 100.0
    row, events, _ = inventory(*sample(z))
    assert len(events) == 2 and row["returned"] == 1 and row["sustained"] == 1
