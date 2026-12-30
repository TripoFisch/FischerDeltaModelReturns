import sqlite3
from contextlib import closing

import pytest
from source_case import (
    HOUR,
    common,
    gate,
    geometry,
    issues,
    records,
    source_keys,
    time_stats,
)


def test_clock_and_missing():
    assert gate([168, 168]) and not gate([167, 336])
    assert (
        common(
            {"in": {1, 2}, "down": {2, 3}, "arm": {1, 3}},
            {"target": "down", "dist_m": {"in": 1, "arm": 2}},
        )
        == 0
    )
    instant = issues()["11-19"]
    assert instant % 86400 == 12 * 3600
    r = time_stats(
        [
            (instant - 900, 2, None, instant + 30, "m3/s"),
            (instant, 3, None, instant, "m3/s"),
            (instant + 900, None, None, instant + 1000, "m3/s"),
            (instant + 3600, 4, "r", instant + 3700, "m3/s"),
        ],
        instant,
    )
    assert r["warm_known_at_issue"] == 1 and r["hourly_future"] == 1 and r["nulls"] == 1


def test_network():
    geo = geometry()
    assert geo["downstream_of_endpoint_m"]["11303500"] == 1495.1
    keys = source_keys()
    assert keys["MST"]["source"] == "cdec" and keys["11272500"]["source"] == "usgs"
    assert set(geo["routes"]["verona"]["dist_m"]) == {"11390500", "FSB", "11424000"}
    assert set(geo["routes"]["vernalis"]["dist_m"]) == {
        "11274550",
        "11290000",
        "11303000",
    }
    assert abs(geo["routes"]["newman_mst"]["dist_m"]["MST"] - 7732.9) < 1.0e-8


def test_query_guards():
    with closing(sqlite3.connect(":memory:")) as conn:
        conn.execute("create table series (id,site,source,parameter,unit)")
        conn.execute("create table obs (series_id,t,value,qualifier,fetched_at)")
        conn.execute(
            "insert into series values (?,?,?,?,?)", (1, "a", "b", "c", "m3/s")
        )
        for h in (-169, -168, 336, 337):
            conn.execute(
                "insert into obs values (?,?,?,?,?)",
                (1, h * HOUR, 1.0, None, h * HOUR + 1),
            )
        source = {"source": "b", "parameter": "c"}
        assert len(records(conn, "a", source, 0)) == 2
        conn.execute("update series set unit=?", ("cfs",))
        with pytest.raises(ValueError, match="Unsupported"):
            records(conn, "a", source, 0)
