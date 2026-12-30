"""A receipt is usable only if its observation and receipt meet the deadline."""

import numpy as np
from availability import coincidence, mask_run, timing


def test_shift_and_omission():
    labels = np.zeros(270, dtype=int)
    labels[11:40] = 4
    labels[71:89] = 4
    gap = labels > 0
    keep = mask_run(gap)
    assert (~keep).sum() == 29
    assert not keep[11] and keep[40]
    x = coincidence(labels, gap, False)
    assert x["qualifies"] and x["high"]["gaps"] == 47
    count = sum(np.count_nonzero(np.roll(gap, j) & gap) >= 47 for j in range(len(gap)))
    assert np.isclose(x["shift_fraction"], count / len(gap))
    y = coincidence(labels, gap, True)
    assert y["high"]["n"] == 18
    assert y["ordinary"]["n"] == 223
    assert not coincidence(labels, np.zeros_like(gap), False)["qualifies"]


def test_late_and_missing():
    ticks = np.arange(100) * 900
    x = np.full(100, 2.0)
    x[0] = np.nan
    receipt = ticks.astype(float) + 900
    receipt[1] = np.nan
    z = timing(x, receipt, ticks)
    assert z["0"]["on_time"] == 97
    assert z["6"]["on_time"] == 73
    assert z["6"]["unknown"] == 1 and z["6"]["later"] == 1
    assert z["6"]["available_at_issue"] == 74
