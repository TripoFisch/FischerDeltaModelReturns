from datetime import UTC, datetime

import numpy as np
import pytest
from check_sonde import interval
from clock_phase import pairs


def test_daily_does_not_identify_phase():
    start = datetime(2026, 9, 4, 7, tzinfo=UTC).timestamp()
    t = start + np.arange(97) * 900
    y = 10.0 + np.sin(np.arange(96) * 4.0 * np.pi / 96)
    shift = np.roll(y, 4)
    a = interval(t, np.r_[999.0, y], "09-04", 7)
    b = interval(t, np.r_[-200.0, shift], "09-04", 7)
    np.testing.assert_allclose(a, b)
    clock = pairs(np.column_stack([np.tile(y, 5), np.tile(shift, 5)]))[0]
    assert clock["shift"] == 60
    assert clock["lag"] == pytest.approx(60, abs=5)


def test_unsupported_day():
    t = datetime(2026, 9, 4, 8, tzinfo=UTC).timestamp() + np.arange(96) * 900
    assert interval(t, np.ones(96), "09-04", 8) is None
