"""Field timetable and immutable reference checks."""

from datetime import datetime

import field
import pytest
from grain_audit import delays, samples, verified


def test_local_clocks():
    both = {"Activity_StartDate": "2022-05-02", "Activity_StartTime": "13:45:00"}
    p = field.record_time(dict(both, Activity_StartTimeZone="PST"))
    d = field.record_time(dict(both, Activity_StartTimeZone="PDT"))
    assert p == datetime.fromisoformat("2022-05-02T21:45:00+00:00")
    assert p - d == field.HOUR
    with pytest.raises(KeyError):
        field.record_time(dict(both, Activity_StartTimeZone=""))


def test_dates():
    assert delays("2024-02-28", "2024-03-01") == 2
    assert delays("2024-02-28", "") is None
    with pytest.raises(ValueError):
        delays("2024-03-01", "2024-02-29")


def test_original_data_fingerprint():
    assert len(samples()) == 416
    with pytest.raises(ValueError):
        verified(field.ROOT / "samples.csv", "0" * 64)
