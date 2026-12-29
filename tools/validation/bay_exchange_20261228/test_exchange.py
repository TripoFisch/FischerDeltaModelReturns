"""Checks for the two directions, quiet water and missing readings."""

import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location(
    "exchange", Path(__file__).with_name("exchange.py")
)
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)


def test_tide_vs_river():
    tide = ex.split([5, 500, 5, 400], 90)
    assert tide["paired"] == tide["excess"] == 100
    assert tide["water"] == tide["residual"] == 0
    river = ex.split([5, 500, 0, 0], 90)
    assert river["paired"] == 0 and river["excess"] == river["residual"] == 50
    assert not any(ex.split([0] * 4, 90).values())


def test_antisymmetry_and_reference():
    a = ex.split([7, 700, 5, 400], 92)
    b = ex.split([5, 400, 7, 700], 92)
    assert all(v == -b[k] for k, v in a.items())
    c = ex.split([7, 700, 5, 400], 60)
    assert c["paired"] == a["paired"] and c["excess"] - a["excess"] == 64


def test_channel_orientation_partial_and_missing():
    measurements = np.array([np.nan] * 50 + [90])
    flux = np.tile([1, 100, 0, 0, 0, 0], (153, 2, 1))
    windows = ex.blocks([(93, 106), (93, 107)], flux, measurements, 12.5)
    assert windows[0]["reference"] is None
    ledger = ex.totals(windows)
    north = ledger["93/106"]
    assert north["all_water"] == -153 and north["water"] == -3
    assert north["excess"] == -30 and ledger["93/107"]["excess"] == 30
    assert north["duration_h"] == 0.25


def test_frozen_replays():
    ex.verify()
    data = {case: ex.run(case) for case in ex.CASES}
    marks = ex.assess(data)
    assert marks["93/106"] == {"positive": 12, "exchange": 0}
    assert marks["92/106"] == {"positive": 0, "exchange": 0}
    assert marks["99/117"] == {"positive": 12, "exchange": 3}
