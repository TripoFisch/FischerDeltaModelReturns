from datetime import datetime

import numpy as np
import pytest
from grain_clock import compare, convert, stress


def reading():
    return {
        "stationId": "OH4",
        "SENSOR_NUM": 221,
        "durCode": "E",
        "units": "FNU",
        "date": "2020-05-12 14:15",
        "value": 2,
    }


def test_duplicates_and_sensor_units():
    now = datetime.fromisoformat("2020-05-12T22:15:00+00:00")

    def read(items):
        return convert(items, now, "OH4", (1.0, 0.0))[4]

    row = reading()
    assert read([row]) == 2.0
    for extra in ([], [row, row], [{**row, "dataFlag": "P"}], [{**row, "value": 0}]):
        assert np.isnan(read(extra))
    with pytest.raises(ValueError):
        read([{**row, "units": "NTU"}])


def test_clock_bounds_and_trailing():
    x = np.arange(1.0, 10.0)
    y = x.copy()
    y[6] = np.nan
    table = compare([{"estimate": z, "level": 7.0} for z in (x, y)])
    assert table["windows"]["15"]["residual_fraction"] == 0.5
    assert table["windows"]["30"]["within"] == 1
    assert table["windows"]["30"]["missing"] == 1
    assert table["trailing"]["n"] == 2
    assert table["centered"]["n"] == 1
    assert table["trailing"]["alternative"]["bias"] == -4.0
    assert table["centered"]["alternative"]["bias"] == -2.0


def test_one_omitted():
    x = np.ones(10)
    assert stress(x, x * 0.9)["both_improve_any_omission"]
    x[1] = 20.0
    assert not stress(x, np.full_like(x, 1.1))["both_improve_any_omission"]
