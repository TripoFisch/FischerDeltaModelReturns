import numpy as np
from frontier import STEP, Panel
from upstream_cold import arrival, upper_limits


def test_missing_and_signed_input():
    a = np.array([[[10.0, np.nan, 5.0], [10.0, 10.0, -5.0], [10.0, 10.0, 5.0]]])
    m, ok, b = upper_limits(a)
    assert m.sum(axis=0).tolist() == [3, 2, 3]
    assert ok.tolist() == [True, False, False]
    assert b["fourfold"][0] == 45.0


def test_branch_upper_bound():
    x = np.array([[[3.0], [4.0], [5.0]], [[5.0], [4.0], [3.0]]])
    _, _, limit = upper_limits(x)
    assert limit["branches"][0] > limit["fourfold"][0]


def test_no_late_feeder_or_future_value():
    q = np.arange(20.0)
    p = Panel("day", "input", "flow", 0, 0, q, np.arange(20) * STEP)
    t = np.array([10 * STEP])
    route = {"dist_m": {"input": 900.0}}
    assert np.allclose(
        arrival({"input": p}, route, None, t, t), [[[8.0], [9.0], [9.0]]]
    )
    p.fetched[4:] = 20 * STEP
    assert not np.isfinite(arrival({"input": p}, route, None, t, t)).any()
