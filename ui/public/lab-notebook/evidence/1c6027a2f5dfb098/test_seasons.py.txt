import sqlite3

import numpy as np

from seasons import H, alternatives, constrained, hourly, initial


def test_windows():
    seq = np.arange(193.)
    t = (seq*H).astype(int).tolist()
    assert hourly((t, seq), 0, 8) is not None
    assert hourly((t, seq), H, 8) is None
    assert hourly((t[:50]+t[51:], seq), 0, 8) is None
    db = sqlite3.connect(":memory:")
    db.execute("create table obs(series_id integer, t integer, value real, fetched_at integer)")
    db.executemany("insert into obs values (1,?,?,?)", [
        (-H, 2., -1), (-2*H, 3., 1), (-4*H, 4., 0), (-7*H, 8., -30)])
    assert initial(db, 1, 0, False)["value"] == 3.
    assert initial(db, 1, 0, True)["value"] == 4.
    db.close()


def test_hydrographs():
    x = np.full(229, 20.)
    x[40:50] = 100.
    old = np.roll(x, 12)[:205]
    result, closure = alternatives(17., x, old)
    for name in ("daily", "restricted"):
        assert closure[name] < 1.e-12
        assert len(result[name]) == 336
        assert result[name][-1] == result["change"][-1]
        np.testing.assert_allclose(np.reshape(result["change"], (-1, 24)).sum(1),
                                   np.reshape(result[name], (-1, 24)).sum(1))
    sample = np.arange(25.)
    np.testing.assert_allclose(constrained(sample, 2*sample, sample+1.), sample, atol=1.e-12)
    for y in (np.zeros(229), x):
        alt, _ = alternatives(y[0], y, y)
        for key in ("daily", "restricted"):
            np.testing.assert_allclose(alt[key], alt["change"], atol=1.e-12)


def test_agency_stops_and_incomplete_measurements():
    from grade import buckets, station_table, rollup
    db = sqlite3.connect(":memory:")
    db.execute("create table obs(series_id integer, t integer, value real, fetched_at integer)")
    db.execute("create table series(id integer, site text, parameter text, source text, unit text)")
    db.execute("insert into series values (1, 'test', 'discharge', 'river', 'm3/s')")
    db.executemany("insert into obs values (1,?,?,?)", [(i*H, 1., i*H+240) for i in range(1, 337)])
    q = np.ones(229)
    variants, _ = alternatives(1., q, q[:205])
    row = dict(start=0, site="test", source="river", cohort="monthly",
               values=dict(cnrfc=q[1:], **variants))
    by_station, skipped = buckets(db, [row])
    summary = list(rollup(list(station_table(by_station))))
    assert not skipped
    for item in summary:
        if item["block"] == "full14":
            assert item["model"] != "cnrfc" and item["pairs"] == 336 and item["ties_cnrfc"] is None
        if item["block"] == "shared":
            assert item["pairs"] == 228 and item["ties_cnrfc"] == 1 and item["wins_cnrfc"] == 0
    db.execute("delete from obs where t<=?", (7*H,))
    short, missing = buckets(db, [row])
    assert not short and missing[0]["cause"] == "coverage"
    db.close()
