"""Synthetic timing and support tests for the surface front."""
import math

from clock_check import average, paired, position, reduce_hours


def test_five_hours_are_not_a_day():
    assert math.isnan(average(reduce_hours([(i*900, 2000.) for i in range(18)]).values()))


def test_equal_hours():
    rows = [(h*3600, float(h)) for h in range(24)]
    assert average(reduce_hours(rows).values()) == 11.5
    rows += [(900, 0.), (1800, 0.), (2700, 0.)]
    assert average(reduce_hours(rows).values()) == 11.5


def test_simultaneous():
    readings = [5000., 4000., 3000., 2400., 1800., 1400.]
    hours = [{h:v for h in range(24)} for v in readings]
    assert paired(hours) == position(readings)
    hours[2] = {h:3000. for h in range(18)}
    hours[3] = {h:2400. for h in range(6,24)}
    assert paired(hours) == (None, "missing")
    hours[2] = {}
    assert paired(hours) == (None, "missing")
