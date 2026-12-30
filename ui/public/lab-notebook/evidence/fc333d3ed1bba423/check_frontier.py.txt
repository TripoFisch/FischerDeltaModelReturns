import numpy as np
from frontier import MISSING, STEP, Panel, sequence, summarize


def source(stamps):
    stamps = np.array(stamps)
    return Panel(
        "toy",
        "toy",
        "demo",
        0,
        0,
        np.where(stamps == MISSING, np.nan, np.arange(len(stamps))),
        stamps,
    )


def test_atomic_and_late_backfill():
    p = source([0, 2000, 2000, 5000, 3800, 5000, 5400])
    z = sequence(p)
    assert z.index.tolist() == [2, 4, 5, 6]
    assert z.before.tolist() == [1, 2, 4, 5]
    assert z.batch.tolist() == [2, 1, 2, 1]
    assert z.at_slots.tolist() == [0, 0, 2, 2, 4, 6]
    assert summarize(p, z)["older_or_same_batch"] == 2


def test_earlier_stamp_does_not_read_future():
    z = sequence(source([0, 0, 0, 0, 0]))
    assert np.array_equal(z.receipt, STEP * np.arange(1, 5))
    assert np.array_equal(z.at_slots, np.arange(1, 5))


def test_empty_source():
    p = source([MISSING] * 40)
    z = sequence(p)
    assert not len(z.index) and max(z.at_slots) == -1


def test_later_changes_do_not_affect_previous_decisions():
    a = sequence(source([0, 1100, 1900, 2900, 3900]))
    b = sequence(source([0, 1100, 1900, MISSING, 3600]))
    assert np.array_equal(a.at_slots[:3], b.at_slots[:3])
    assert np.array_equal(a.before[:2], b.before[:2])


def test_previous_input_availability():
    p = source([3000, 1000, 2100, 3100, 4000])
    z = sequence(p)
    assert z.before[0] == -1
    assert z.samples[2] == 3
