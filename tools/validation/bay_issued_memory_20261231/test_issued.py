"""Controls for forecast timing, release identity and duplicated observations."""
from pathlib import Path
import sys
import sqlite3
from contextlib import closing
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.validation.bay_issued_memory_20261231 import issued as m


def test_earlier_hours_and_gaps():
    t = np.arange(20, 45) * m.HOUR
    values = np.arange(25.)
    assert m.reference(t, values, 45*m.HOUR) == (24., 12.)
    assert m.reference(t, values, 52*m.HOUR) is None
    assert m.reference(t[-17:], values[-17:], 45*m.HOUR) is None
    with pytest.raises(ValueError):
        m.reference(t, values, t[-1])


def test_other_cycles_and_unpublished_rows_never_enter():
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
        CREATE TABLE points (site,source,id,reach,field,parameter,relation);
        INSERT INTO points VALUES ('g','src',1,'bay','temperature','water_temperature',NULL);
        CREATE TABLE predictions (cycle,kind,point,t,value);
        """)
        for cycle, kind, offset in [(100, "live", 0), (100,"test",3000), (99,"live",-300)]:
            db.executemany("INSERT INTO predictions VALUES (?,?,?,?,?)",
                           [(cycle, kind, 1, 100+h*m.HOUR, h+offset) for h in range(27)])
        sites = {"g":("src",1,False)}
        _, d = m.changes(db, 100, sites)
        assert d["g"][100] == -12 and d["g"][100+26*m.HOUR] == 14
        db.execute("INSERT INTO predictions VALUES (100,'live',1,100,2)")
        with pytest.raises(ValueError,match="Ambiguous"):
            m.changes(db, 100, sites)


def test_earliest_published_reading():
    rows = [("a", 50, 2, {"issued":4}, 20, True), ("a", 50, 4, {"issued":9}, 10, True)]
    r = m.report(rows, {})
    assert r["stats"]["unique"]["rmse"]["issued"] == 3
    assert r["stats"]["all"]["cases"] == 2
