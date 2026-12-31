"""Real observation clocks and deliberately incomplete tidal days."""
from fdmr_runner import overlays
from fdmr_store import Value


class Gauges:
    def __init__(self, raw):
        self.raw = raw

    def values(self, source, site, parameter, start, end, present):
        assert present and end - start == 86400
        return [Value(start + offset, value) for offset, value in self.raw.get(site, [])]


def measure(predictions):
    [day] = overlays.measured_crossings(Gauges(predictions), "test", {"b": 10., "a": 0., "c": 20.},
                                        "specific_conductance", 2640., -86400, 86400)
    return day


def hourly(value, hours=range(24)):
    return [(h * 3600, value) for h in hours]


def test_crossing_common_hours_only():
    full = {"a": hourly(3000.), "b": hourly(2280.)}
    assert measure(full)["km"] == 5.
    b = hourly(2280., range(18))
    a = hourly(3000., range(18)) + hourly(5000., range(18,24))
    assert measure({"a": a, "b": b})["km"] == 5.
    assert measure({"a": hourly(3000., range(6,24)), "b": b})["outside"] == "missing"


def test_short_burst_and_missing_bracket():
    burst = [(t*900, 2400.) for t in range(38)]
    assert measure({"a": hourly(3000.), "b": burst, "c": hourly(2100.)})["km"] is None
    assert measure({"a": hourly(3000.), "c": hourly(2100.)})["outside"] == "missing"
    assert measure({"b": hourly(1800.)})["outside"] == "missing"


def test_endpoints_and_inconsistent_crossing():
    assert measure({"a": hourly(2500.)})["outside"] == "seaward"
    assert measure({s: hourly(2700.) for s in "abc"})["outside"] == "landward"
    a = hourly(2550.,range(18)) + hourly(3500.,range(18,24))
    assert measure({"a": a, "b": hourly(2420.,range(18))})["outside"] == "missing"


def test_one_value_per_hour_and_nonfinite_samples():
    a = hourly(3000.) + [(900, 3000.), (1800, 3000.), (2700, float("nan"))]
    assert measure({"a": a, "b": hourly(2280.)})["km"] == 5.
