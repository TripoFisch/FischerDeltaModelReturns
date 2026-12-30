import numpy as np
from frontier import STEP, Panel
from packet_cases import packet
from packet_history import choose, historical, records, regular, vector


def test_all_cadences_match_one_sided_sample():
    x = np.r_[np.full(100, 50.0), 200.0, np.full(103, 51.0)]
    stamps = np.arange(len(x)) * STEP
    p = Panel("toy", "demo", "usgs", 0, 0, x, stamps)
    d = choose(p, STEP)
    expected = vector(p, d)
    for minutes in (15, 60, 180):
        ids, _, _, mask = regular(p, d, minutes)
        before = historical(p, packet(stamps, minutes), ids)
        for k in before:
            assert np.array_equal(before[k], expected[k][mask])


def test_historical_and_latest_separate():
    x = np.full(100, 10.0)
    x[32] = 100.0
    stamps = np.arange(len(x)) * STEP
    p = Panel("toy", "demo", "usgs", 0, 0, x, stamps)
    rows = records(p)
    assert rows["60"]["natural"] >= 1 and rows["60"]["natural_current"] == 0
    assert rows["60"]["current"] < rows["60"]["measurements"]


def test_late_insertion_does_not_create_an_earlier_alert():
    x = np.full(140, 10.0)
    a = np.arange(len(x)) * STEP
    a[0:12] = 100 * STEP
    p = Panel("toy", "demo", "usgs", 0, 0, x, a)
    e = historical(p, a, [12, 13])
    assert not e["support"].any()
