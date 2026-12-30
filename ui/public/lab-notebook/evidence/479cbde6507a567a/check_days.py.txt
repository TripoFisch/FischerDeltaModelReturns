import numpy as np
from actual_hold import START, verifying
from daily_origins import METHODS, aggregate, horizon, instability, score


def test_incomplete_week_not_counted():
    assert horizon(np.ones(670), 672) is None
    assert len(horizon(np.ones(672), 672)) == 672


def test_last_day_unsupported_at_freeport():
    x = np.ones(START + 96)
    y = verifying(x, 100)
    assert len(y) == 96 and not np.isfinite(y).any()
    assert np.isfinite(verifying(x, 1)).sum() == 96


def test_endpoints_only_inside_measured_interval():
    x = np.ones(START + 192)
    y = verifying(x, 100)
    assert np.isfinite(y[:96]).sum() == 46
    assert np.isfinite(y).sum() == 93


def test_common_denominator_and_tie():
    y = np.r_[np.nan, 3.0, 6.0]
    h = np.full(3, 2.0)
    s = score(y, h)
    row = {**s, "sensitivity": instability(y, h, h)}
    r = aggregate({"case": dict.fromkeys(METHODS, row)})
    assert r["targets"] == 2 and r["direct"]["wins"] == r["direct"]["losses"] == 0
