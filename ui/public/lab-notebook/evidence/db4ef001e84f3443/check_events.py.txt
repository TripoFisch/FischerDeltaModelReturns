"""Synthetic optical support and cross-stage timing controls."""

import numpy as np
import river_events as ev


def test_shapes():
    a = np.full(80, 2.0)
    a[[1, 3, 4, 6, 7, 8, 9, 12, 17, 79]] = 6.0
    a[16] = np.nan
    a[13] = 4.0
    tag, out = ev.event(a, 6)
    assert out["threshold"] == 4.0
    assert tag[13] == 0 and tag[16] == -1 and tag[17] == 3
    assert out["counts"] == {
        "other": 69,
        "single": 2,
        "short": 2,
        "uncertain": 2,
        "sustained": 4,
    }
    assert ev.event(np.full(20, np.nan), 6)[1] == {"observed": 0}
    info = ev.errors(a, 2.0, tag)
    assert info["parts"]["sustained"] == 64.0
    assert np.isclose(sum(info["parts"].values()), info["sse"])


def test_timing_never_wraps():
    flow = np.arange(61) - 29.5
    x = np.ones_like(flow)
    x[[0, 30]] = 9.0
    tags, _ = ev.event(x, 3)
    z = ev.relation(flow, x, tags)
    assert z["near"]["hits"] == 1 and z["far"]["hits"] == 0
    assert z["timing_hits"] == 1
    assert all(
        v["fast"]["n"] + v["slow"]["n"] == 53 for v in z["offsets_minutes"].values()
    )
    assert z["offsets_minutes"]["-15"]["negative"]["hits"] == 1
    assert z["offsets_minutes"]["0"]["positive"]["hits"] == 1
    flow[31] = np.nan
    z = ev.relation(flow, x, tags)
    assert z["near"]["hits"] == 0 and z["timing_hits"] == 0
    assert z["flux"]["both"]["n"] == 60
    assert z["flux"]["both"]["peak_fraction"] > 0


def test_gaps():
    a = np.arange(30, dtype=float)
    a[-2:] = np.nan
    assert ev.coverage(a)["last_age_min"] == 30
    assert ev.coverage(a[:0]) == {"slots": 0, "n": 0}
