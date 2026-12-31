import numpy as np
from event_rules import apply, flags


def test_reversals_and_transient():
    t = np.arange(200.0)
    past = {i: (1.0 + i / 5, i) for i in range(20)}
    a = flags(t, np.full(len(t), 2.0), past, 1)
    assert all(a.values())
    storm = np.where((t >= 50) & (t < 100), 4.5, 2.0)
    b = flags(t, storm, past, 1)
    assert b["envelope"] and not b["double"]
    assert flags(t, -storm, past, -1) == b
    assert flags(t, storm - 3, past, 1) is None
    assert flags(t, 3 - storm, past, 1) is None


def test_identity_and_safety():
    curves = {"steady": [1], "memory": [2], "lasting": [3]}
    apply(curves, None)
    assert curves["double_memory"] == [3]
    apply(curves, {"range": True, "envelope": False, "double": True})
    assert curves["range_memory"] == [2] and curves["double_steady"] == [1]
    assert curves["envelope_steady"] == [3]
