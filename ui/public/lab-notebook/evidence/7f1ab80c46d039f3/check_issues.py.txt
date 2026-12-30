import pytest
from agency_window import forecast_support, inspect, issue_stamp
from source_case import HOUR


def test_native_issue():
    t = issue_stamp("2026090308")
    r = [
        (t + HOUR, "2026090307", t - 1),
        (t + 2 * HOUR, "2026090308", t + 1),
        (t + 3 * HOUR, "2026090309", t + 2),
    ]
    s = forecast_support(r, t)
    assert s["available"] == 1 and s["received_by_issue"] == 0
    assert s["at_or_before_issue"] == 2


def test_later_and_bad():
    t = issue_stamp("2026111912")
    assert forecast_support([(t + HOUR, "2026111913", t + HOUR)], t)["available"] == 0
    with pytest.raises(ValueError):
        issue_stamp("20260100")
    with pytest.raises(ValueError):
        forecast_support([(t, "2026111912", t)], t)


def test_overlap():
    hours = inspect()["overlap_hours"]
    assert sum(hours.values()) == hours["11-19"] == 284.0
