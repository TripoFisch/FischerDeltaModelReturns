"""A tidal input must never be held at the mean of a truncated tide."""

import math

import pytest
from fdmr_plugins.river_routing.calibration import running_mean
from fdmr_runner import delta
from fdmr_store import Store, Value


def test_all_complete_windows_and_only_complete_windows():
    assert running_mean([1, 2, 3], 3) == [None, 2, None]
    assert running_mean([1, 2, 3, 4, 5], 4) == [None, None, 2.5, 3.5, None]
    assert running_mean([1, 2], 3) == [None, None]
    assert running_mean([1, 2, 3], 1) == [1, 2, 3]
    assert running_mean([1, 2, None, None, 5], 5) == [None] * 5
    assert running_mean([1, 2, None, 4, 5], 5) == [None, None, 3, None, None]
    with pytest.raises(ValueError):
        running_mean([1], 0)


@pytest.mark.parametrize("phase", [0, 12, 25, 51, 74])
@pytest.mark.parametrize("supply", ["absent", "past_only"])
def test_unforecast_tide_keeps_last_full_mean(phase, supply):
    store = Store()
    now = 1796472000
    h = delta.STEP
    record = [
        Value(now + j * h, 300 + 100 * math.sin((j + phase) * math.tau / 100))
        for j in range(-299, 1)
    ]
    # Including this report would contaminate both the final window and the hold.
    store.put_values(
        "usgs", "point", "discharge", "m3/s", record + [Value(now + h, 4000.0)]
    )
    if supply == "past_only":
        store.put_values(
            "cnrfc", "point", "discharge", "m3/s", [Value(now, 123.0, "2026120512")]
        )
    feed = {
        "source": "usgs",
        "site": "point",
        "parameter": "discharge",
        "average_h": 25,
        "forecast": {"source": "cnrfc", "point": "point", "group": "example"},
    }
    series, how = delta.carried_on(store, feed, now - 299 * h, 500, now, True)
    assert "held" in how and "25 h" in how
    assert series == pytest.approx([300.0] * 500)
    raw = dict(feed)
    raw.pop("average_h")
    values, _ = delta.carried_on(store, raw, now - 299 * h, 500, now, False)
    assert values[-1] == pytest.approx(record[-1].value)
