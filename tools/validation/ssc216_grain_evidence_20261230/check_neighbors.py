from datetime import datetime, timedelta

import numpy as np
from neighbors import contrast, interval, matches, tally


def sample(day, level, hr=0, method="SED16"):
    t = datetime(2020, 1, 1) + timedelta(day, hours=hr)
    return {
        "day": t.date(),
        "time": t,
        "level": level,
        "estimate": np.ones(9),
        "method": method,
    }


def test_no_duplicate_matching():
    left = [sample(d, 5) for d in [0, 1, 2]]
    right = [sample(1, 2, hr=3)]
    assert not matches(left, right, "strict")
    assert matches(left, right, "week") == [(left[1], right[0])]
    assert matches(left, right, "same_method") == [(left[1], right[0])]
    right[0]["method"] = "SED10"
    assert not matches(left, right, "same_method")
    assert len(matches(left, right, "same_day")) == 1


def test_outage_cannot_back_stress():
    a = [sample(d, 8) for d in range(8)]
    b = [sample(d, 2) for d in range(8)]
    assert contrast(a, b)["supported"] and contrast(b, a)["supported"]
    a[0]["estimate"][3] = np.nan
    assert interval(a[0]) is None
    assert not contrast(a, b)["supported"]


def test_clock_and_stress():
    a = sample(0, 2)
    b = sample(0, 2, hr=2)
    m = tally(matches([a], [b], "strict"))
    assert m["ties"] == 1 and m["two_sided_sign"] == 1
    assert m["same_under_stress"] == 0
