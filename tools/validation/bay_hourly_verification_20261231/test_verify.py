"""Constructed cases only. No unobserved live forecast receives a score."""
import sqlite3

import numpy as np

from verify import Observations, HOUR, blocks, frozen_hold, reference_id


def sample(omit=None, stop=55, published=1, with_rival=True):
    times = np.arange(49, 55) * HOUR
    actual = np.zeros(6)
    forecasts = {t: val for t, val in zip(times, [1, 1, 1, 1, 1, 3]) if t != omit}
    reference = {t: 2 for t in times[2:]} if with_rival else {}
    return blocks(0, published, stop*HOUR, forecasts, times, actual, reference, lambda t: 0.5)


def test_uses_only_actual_pairs():
    row, = sample()
    assert row["day"] == 3 and row["available"] == 6 and row["blocks"] == 1
    assert row["sparse"]["rmse"] == 3.0
    assert np.isclose(row["hourly"]["rmse"], (14/6)**0.5)
    assert row["matchedDsm2"]["hours"] == row["dsm2"]["hours"] == 4
    assert row["hold"]["hours"] == row["matchedHold"]["hours"] == 6


def test_no_target_before_matching_window_or_release():
    assert sample(stop=54) == []
    row, = sample(published=49*HOUR)
    assert row["available"] == 5 and row["hourly"] is None


def test_partial_is_not_a_loss_or_a_fill():
    row, = sample(omit=52*HOUR)
    assert row["blocks"] == 0 and row["available"] == 5
    assert row["sparse"] is None and row["hold"] is None
    row, = sample(with_rival=False)
    assert row["dsm2"] is None and row["hourly"]["hours"] == 6


def test_suspect_and_duplicate_observations():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE series(id,source,site,parameter);
        CREATE TABLE obs(series_id,t,value,qualifier);
        INSERT INTO series VALUES (1,'usgs','A','discharge');
        INSERT INTO obs VALUES (1,1,3,'Provisional'),(1,2,5,'Approved'),(1,3,12,'Rejected'),
            (1,4,3,'Approved'),(1,4,4,'Approved');
    """)
    for sensitivity, expected in [(True, [2]), (False, [1, 2])]:
        values = Observations(db, sensitivity).values("usgs","A","discharge",0,6)
        assert [r.t for r in values] == expected
    db.close()


def test_reference_and_hold_require_proof():
    assert frozen_hold(None, 0, 1, 2, 100) is None
    assert reference_id({"reaches":[{"id":"delta","now":1}]}) is None
    assert reference_id({"reaches":[{"id":"delta","now":1,"flow_source":"model ref"}]}) == (1, "ref")
