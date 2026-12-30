import numpy as np
import pytest
from frontier import Panel
from online_replay import compare
from river_review import SLOTS, STEP, ReviewStream


def test_start_timeout_and_historical_update():
    stream = ReviewStream()
    first = stream.accept(STEP, [(STEP, 700.0)])
    assert first.reading == 700 and first.status == "insufficient_history"
    assert stream.accept(2 * STEP, [(0, 20.0)]) is None
    assert stream.accept(3 * STEP, [(STEP, 42.0)]) is None
    assert first.reading == 700 and first.status == "insufficient_history"
    for i in range(4, 440):
        stream.accept(i * STEP, [(i * STEP, 5.0)])
    assert stream.size == SLOTS
    report = stream.accept(990 * STEP, [(990 * STEP, 0.0)])
    assert report.status == "insufficient_history" and stream.size == 1


def test_unknown_batches_are_atomic():
    s = ReviewStream()
    s.accept(0, [(0, 1.0)])
    for batch in (
        [],
        [(STEP, 1.0), (STEP, 2.0)],
        [(0, 0.0), (1, 2.0)],
        [(STEP, np.nan)],
        [(2 * STEP, 0.0)],
    ):
        with pytest.raises(ValueError):
            s.accept(STEP, batch)
    assert s.size == 1
    assert s.accept(STEP, [(STEP, 1.0)]).age_seconds == 0
    with pytest.raises(ValueError):
        s.accept(1, [(0, 2.0)])


def test_actual_value_retained():
    s = ReviewStream()
    t = STEP * 140
    s.accept(t, [(i * STEP, -20.0) for i in range(141)])
    alert = s.accept(t + STEP, [(t + STEP, 600.0)])
    assert alert.reading == 600.0 and alert.status == "review"
    assert not alert.check(-20.0)


def test_blind_tide_and_late_delivery():
    q = 100 + 220 * np.sin(np.arange(560) * 2 * np.pi / 49.67)
    q[380:385] = np.nan
    stamp = np.arange(len(q)) * STEP
    stamp[320:325] += 20 * STEP
    p = Panel("toy", "a", "synthetic", 0, 0, q, stamp)
    result, peak = compare(p, None)
    assert peak <= SLOTS
    assert not any(result["failures"].values())


def test_complete_simultaneous_batch():
    s = ReviewStream()
    data = [(i * STEP, 5.0) for i in range(100)]
    observed = s.accept(100 * STEP, list(reversed(data)))
    assert observed.measured_at == 99 * STEP and observed.status == "unflagged"
    assert observed.age_seconds == STEP
