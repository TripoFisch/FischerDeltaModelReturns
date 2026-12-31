"""CDEC acquisitions and corrections have independent arrival clocks."""

import sqlite3

import pytest
from fdmr_adapters import cdec
from fdmr_store import Store, Value

S = 1000000
T = cdec.to_utc("2026-12-01 0:00")
KEY = ("cdec", "BND", "water_temperature")


class Page:
    flag = " "
    temperature = 53.6

    def get_json(self, url):
        return [
            {
                "stationId": "BND",
                "SENSOR_NUM": 25,
                "units": "DEG F",
                "value": self.temperature,
                "date": "2026-12-01 0:00",
                "dataFlag": self.flag,
            }
        ]


@pytest.mark.parametrize("many", [False, True])
def test_repeat_preserves_receipt_and_refresh(many, monkeypatch):
    # All receipts are later than the station measurement, including revisions.
    store = Store()
    page = Page()
    c = cdec.CdecAdapter(store, page)

    def poll(clock):
        monkeypatch.setattr("fdmr_store.time.time", lambda: T + clock)
        if many:
            assert c.fetch_many(["BND"], [KEY[2]], T, T + 3600) == {KEY[1:]: 1}
        else:
            assert c.fetch_values(KEY[1], KEY[2], T, T + 3600) == 1
        assert store.latest(*KEY) == (T, T + clock)

    poll(3600)
    poll(7200)
    assert store.snapshot_values(*KEY, T, T + 1, T + 3601)[0][-1] == T + 3600
    page.temperature = 55.4
    poll(10800)
    assert not store.snapshot_values(*KEY, T, T + 1, T + 7201)
    page.temperature = 53.6
    poll(14400)
    assert not store.snapshot_values(*KEY, T, T + 1, T + 10801)
    page.flag = "P"
    poll(18000)
    poll(21600)
    assert store.latest(*KEY, qualifier="P") == (T, T + 21600)
    assert store.values(*KEY, T, T + 1)[0].qualifier == "P"
    page.flag = " "
    poll(25200)
    assert not store.snapshot_values(*KEY, T, T + 1, T + 21600)
    assert store.snapshot_values(*KEY, T, T + 1, T + 25200)[0][2:] == (None, T + 25200)
    store.close()


def test_empty_older_and_failed_write(monkeypatch):
    store = Store()
    c = cdec.CdecAdapter(store, Page())
    assert c._save("BND", KEY[2], "degC", []) == 0
    assert store.unit(*KEY) == "degC"
    monkeypatch.setattr("fdmr_store.time.time", lambda: T + S)
    c._save("BND", KEY[2], "degC", [Value(T, 1.0)])
    monkeypatch.setattr("fdmr_store.time.time", lambda: T + 2 * S)
    c._save("BND", KEY[2], "degC", [Value(T - 3600, 2.0)])
    assert store.latest(*KEY) == (T, T + S)
    store._db.execute(
        "CREATE TRIGGER reject_next BEFORE INSERT ON obs_refresh "
        "BEGIN SELECT RAISE(ABORT,'test rejection'); END"
    )
    with pytest.raises(sqlite3.IntegrityError, match="test rejection"):
        c._save("BND", KEY[2], "degC", [Value(T, 3.0)])
    assert store.values(*KEY, T, T + 1) == [Value(T, 1.0)]
    assert store.latest(*KEY) == (T, T + S)
    store.close()
