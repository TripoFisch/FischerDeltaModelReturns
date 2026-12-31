import sqlite3

import numpy as np

from fdmr_runner import ledger
from fdmr_store import Store, Value

HOUR = 3600


def test_published_times_are_utc():
    assert ledger.stamp("1970-01-02T01:00Z") == 86_400 + HOUR


def test_values_between_steps_are_linear_and_none_outside():
    v = np.array([[0.0, 10.0], [4.0, 20.0]])
    got = ledger.at_times(1000, 900, v, np.array([1000, 1450, 1900, 3000]))
    assert got[1].tolist() == [2.0, 15.0] and np.isnan(got[3]).all()


def test_a_cycle_is_kept_only_when_the_last_is_six_hours_old(tmp_path):
    db = ledger.connect(tmp_path / "l.sqlite")
    db.execute("INSERT INTO cycles (cycle, recorded, made) VALUES (?,?,?)", (100 * HOUR, 0, ""))
    index = {"now": 100 * HOUR + 2 * HOUR}
    assert ledger.record(db, tmp_path, tmp_path, index, Store()) == 0  # too soon: nothing read


def test_scores_measured_less_predicted_by_lead_time():
    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    db.execute("INSERT INTO points VALUES (1, 'river', 'usgs', 'G', 'discharge', 'flow', 3, 'Gauge', NULL)")
    c0 = 1000 * HOUR
    db.executemany("INSERT INTO predictions (cycle, point, t, value) VALUES (?,?,?,?)", [
        (c0, 1, c0 + 1 * HOUR, 100.0),    # lead 1 h
        (c0, 1, c0 + 30 * HOUR, 110.0),   # lead 30 h
        (c0, 1, c0 + 31 * HOUR, 90.0),    # lead 31 h, no reading near it
        (c0, 1, c0 + 400 * HOUR, 50.0)])  # not yet come
    db.execute("INSERT INTO cycles (cycle, recorded, made) VALUES (?,?,?)", (c0, 0, ""))
    store = Store()
    store.put_values("usgs", "G", "discharge", "m3/s", [Value(c0 - 600, 100.0, None), Value(c0 + HOUR + 600, 104.0, None),
                                                       Value(c0 + 30 * HOUR - 900, 105.0, None), Value(c0 + 32 * HOUR, 70.0, None)])
    got = ledger.score(db, store, now=c0 + 40 * HOUR)
    assert got["cycles"] == 1 and got["cycles_by_kind"] == {"live": 1}
    assert [(g["kind"], g["lead"], g["pairs"], g["mean_misfit"]) for g in got["groups"]] == [("live", "0-6 h", 1, 4.0), ("live", "1-2 days", 1, -5.0)]
    # Persistence held the 100 read just before the cycle: missed by 4 and 5.
    assert got["points"][0]["leads"]["live 0-6 h"] == {"pairs": 1, "mean_misfit": 4.0, "rms_misfit": 4.0, "persistence_pairs": 1, "rms_persistence": 4.0, "skill_vs_persistence": 0.0}
    assert got["groups"][1]["skill_vs_persistence"] == 0.0
    # By lead day, in the standard measures (modelled less observed): day 1 the
    # 1 h lead (100 against 104), day 2 the 30 h lead (110 against 105).
    days = ledger.by_lead_day(db, store, now=c0 + 40 * HOUR)
    assert [(d["lead_day"], d["model"]["n"], d["model"]["bias"]) for d in days] == [(1, 1, -4.0), (2, 1, 5.0)]
    assert days[0]["persistence"]["bias"] == -4.0 and days[0]["skill_vs_persistence"] == 0.0
    # By issue day and target day, for the review page (#131): c0 is 1970-02-11 16:00 UTC, so the
    # 1 h lead falls on the issue day and the 30 h lead two days on.
    f = ledger.forecast_days(db, store, now=c0 + 40 * HOUR)
    assert f["points"][0]["site"] == "G" and f["columns"][:6] == ["point", "kind", "issue_day", "target_day", "lead_days", "n"]
    rows = [dict(zip(f["columns"], r)) for r in f["rows"]]
    assert [(r["issue_day"], r["target_day"], r["lead_days"], r["bias"]) for r in rows] == [
        ("1970-02-11", "1970-02-11", 0, -4.0), ("1970-02-11", "1970-02-12", 1, 5.0)]
    assert rows[0]["persistence_rmse"] == 4.0 and rows[0]["skill_vs_persistence"] == 0.0
    assert f["versions"] == {}  # this cycle's record names no model version


def test_each_issue_day_names_the_model_versions_that_ran_it():
    import json

    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    c0 = 1000 * HOUR  # 1970-02-11 16:00 UTC
    v1 = {"code": "aaa", "region": "r1", "calibration": "c1"}
    v2 = {"code": "bbb", "region": "r1", "calibration": "c1"}
    db.executemany("INSERT INTO cycles (cycle, kind, recorded, made) VALUES (?,?,?,?)", [
        (c0, "live", 0, json.dumps({"model_version": v1})),
        (c0 + 6 * HOUR, "live", 0, json.dumps({"model_version": v2})),
        (c0 + 7 * HOUR, "live", 0, json.dumps({"model_version": v2})),
        (c0 + 6 * HOUR, "hindcast", 0, json.dumps({"model_version": v1}))])
    got = ledger.versions_by_day(db, c0 - HOUR, c0 + 10 * HOUR)
    assert got == {"1970-02-11": {"live": [v1, v2], "hindcast": [v1]}}


def test_model_versions_are_read_from_the_record_as_it_is_kept():
    import json
    import zlib

    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    c0 = 1000 * HOUR
    v = {"code": "aaa", "region": "r1", "calibration": "c1"}
    # record() keeps how the cycle was made compressed, as hex.
    kept = zlib.compress(json.dumps(ledger.made_of({"model_version": v, "reaches": []})).encode()).hex()
    db.execute("INSERT INTO cycles (cycle, kind, recorded, made) VALUES (?,?,?,?)", (c0, "live", 0, kept))
    assert ledger.versions_by_day(db, c0 - HOUR, c0 + HOUR) == {"1970-02-11": {"live": [v]}}


def test_each_scored_station_has_its_hourly_series():
    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    db.execute("INSERT INTO points VALUES (1, 'river', 'usgs', 'G', 'water_temperature', 'temperature', 3, 'Gauge', NULL)")
    db.execute("INSERT INTO points VALUES (2, 'river', 'usgs', 'H', 'water_temperature', 'temperature', 4, 'Unread', NULL)")
    day = 86_400
    d0 = 40 * day  # 1970-02-10 00:00 UTC
    c1, c2, c3 = d0 + HOUR, d0 + 7 * HOUR, d0 + day + HOUR  # two cycles the first day, one the next
    rows = []
    for c in (c1, c2, c3):
        rows += [(c, "live", 1, c + h * HOUR, 10.0 + 0.1 * h, 9.0) for h in range(0, 3)]
    rows += [(c1, "live", 2, c1, 5.0, None)]  # a station with no readings: not scored
    rows += [(c1, "hindcast", 1, c1 + HOUR, 11.0, None)]
    db.executemany("INSERT INTO predictions (cycle, kind, point, t, value, source) VALUES (?,?,?,?,?,?)", rows)
    store = Store()
    # A reading every hour from before the first cycle, rising 0.05 an hour; one hour missing.
    store.put_values("usgs", "G", "water_temperature", "degC",
                     [Value(d0 - 2 * HOUR + k * HOUR, 10.0 + 0.05 * k, None) for k in range(40) if k != 10])
    now = d0 + 30 * HOUR
    s = ledger.station_series(db, store, now, days=2)
    assert s["format"] == "fdmr-station-series" and s["step"] == HOUR and s["leads_h"][:3] == [0, 1, 2]
    assert [p["site"] for p in s["points"]] == ["G"]  # H has no readings
    p = s["points"][0]

    def whole(xs):  # each list is given as changes: added up
        out, acc = [], 0
        for x in xs:
            acc += x or 0
            out.append(None if x is None else acc)
        return out

    assert ledger._changes([5, None, 7, 6]) == [5, None, 2, -1] and whole([5, None, 2, -1]) == [5, None, 7, 6]
    # Spread 9.0 (the source model) to 11.95, over 200 steps: 0.0148, kept to 0.01.
    assert p["q"] == 0.01 and ledger._quantum(np.array([0.0, 50.0])) == 0.2 and ledger._quantum(np.array([3.0, 3.0])) == 0.001
    assert s["start"] == now - 2 * day and len(p["measured"]) == s["hours"] == 49
    measured = whole(p["measured"])
    at = lambda t: measured[(t - s["start"]) // HOUR]  # noqa: E731
    assert at(d0) == 1010 and at(d0 + 8 * HOUR) is None  # 10.10; the missing hour
    # The first cycle of each day only, per kind; persistence the reading at its time.
    assert [(f["kind"], f["cycle"]) for f in p["forecasts"]] == [("hindcast", c1), ("live", c1), ("live", c3)]
    live = p["forecasts"][1]
    assert live["issue_day"] == "1970-02-10" and whole(live["values"]) == [1000, 1010, 1020] and whole(live["source_less_forecast"]) == [-100, -110, -120]
    assert live["persistence"] == 1015  # 10.15 at 01:00
    assert whole(p["forecasts"][0]["values"]) == [None, 1100] and "source_less_forecast" not in p["forecasts"][0]


def test_lead_bands_cover_every_kept_lead():
    assert all(ledger._band(lead) for lead in ledger.LEADS_S)
    assert ledger._band(0) == "0-6 h" and ledger._band(15 * 24 * HOUR) == "5-15 days"


def test_archived_forecast_in_force_at_a_time(tmp_path):
    from fdmr_adapters import cnrfc

    d = tmp_path / "G"
    d.mkdir()
    for issue in ("2026112106", "2026112112", "2026112118"):
        (d / f"{issue}.zip").write_bytes(issue.encode())
    t = cnrfc.issue_time("2026112112") + 3600
    assert cnrfc.archived_issue(tmp_path, "G", t) == b"2026112112"
    assert cnrfc.archived_issue(tmp_path, "G", cnrfc.issue_time("2026112106") - 1) is None


def test_a_hindcast_never_replaces_the_live_cycle_at_the_same_time():
    """Both are kept and scored apart (#54)."""
    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    db.execute("INSERT INTO points VALUES (1, 'river', 'usgs', 'G', 'discharge', 'flow', 3, 'Gauge', NULL)")
    c0 = 1000 * HOUR
    for kind, v in (("live", 100.0), ("hindcast", 96.0)):
        db.execute("INSERT OR REPLACE INTO cycles (cycle, kind, recorded, made) VALUES (?,?,?,?)", (c0, kind, 0, ""))
        db.execute("INSERT OR REPLACE INTO predictions (cycle, kind, point, t, value) VALUES (?,?,?,?,?)", (c0, kind, 1, c0 + HOUR, v))
    store = Store()
    store.put_values("usgs", "G", "discharge", "m3/s", [Value(c0, 100.0, None), Value(c0 + HOUR, 104.0, None)])
    got = ledger.score(db, store, now=c0 + 2 * HOUR)
    assert got["cycles_by_kind"] == {"hindcast": 1, "live": 1}
    assert {g["kind"]: g["mean_misfit"] for g in got["groups"]} == {"live": 4.0, "hindcast": 8.0}


def _assert_point_index(db):
    columns = [row[2] for row in db.execute("PRAGMA index_info(predictions_point_cycle_kind_t)")]
    assert columns == ["point", "cycle", "kind", "t"]


def test_ordered_point_lookup_on_new_and_reopened_ledgers(tmp_path):
    path = tmp_path / "points.sqlite"
    store = Store()
    store.put_values("usgs", "G", "discharge", "m3/s", [Value(t, 12.0) for t in (1, 2, 3, 4)])
    db = ledger.connect(path)
    _assert_point_index(db)
    db.execute("INSERT INTO points VALUES (1, 'river', 'usgs', 'G', 'discharge', 'flow', 3, 'Gauge', NULL)")
    rows = [(2, "live", 1, 4, 12.1, None), (1, "live", 1, 4, 11.9, 10.0),
            (1, "live", 1, 3, 11.6, 11.0), (1, "hindcast", 1, 4, 12.2, None)]
    db.executemany("INSERT INTO predictions VALUES (?,?,?,?,?,?)", rows)
    db.commit()
    db.close()
    db = ledger.connect(path)
    try:
        _assert_point_index(db)
        # Enforce the same traversal order even if SQLite changes its plan.
        db.execute("PRAGMA reverse_unordered_selects = ON")
        matches = list(ledger._matches(db, store, 3, 4))
        assert [(c, k, t, v, src) for _, k, c, t, _, v, _, src in matches] == [
            (c, k, t, v, src) for c, k, _, t, v, src in sorted(rows)]
    finally:
        db.close()
        store.close()


def test_a_ledger_from_before_is_migrated_whole(tmp_path):
    path = tmp_path / "old.sqlite"
    old = sqlite3.connect(str(path))
    old.executescript("""
        CREATE TABLE cycles (cycle INTEGER PRIMARY KEY, recorded INTEGER NOT NULL, made TEXT NOT NULL, kind TEXT NOT NULL DEFAULT 'live');
        CREATE TABLE points (id INTEGER PRIMARY KEY, reach TEXT NOT NULL, source TEXT NOT NULL, site TEXT NOT NULL,
            parameter TEXT NOT NULL, field TEXT NOT NULL, element INTEGER NOT NULL, name TEXT,
            UNIQUE (reach, source, site, parameter, field, element));
        CREATE TABLE predictions (cycle INTEGER NOT NULL, point INTEGER NOT NULL, t INTEGER NOT NULL, value REAL NOT NULL,
            PRIMARY KEY (cycle, point, t)) WITHOUT ROWID;
        INSERT INTO cycles VALUES (10, 0, '', 'live'), (20, 0, '', 'hindcast');
        INSERT INTO predictions VALUES (10, 1, 11, 1.0), (20, 1, 21, 2.0);
    """)
    old.commit()
    old.close()
    db = ledger.connect(path)
    _assert_point_index(db)
    assert sorted(db.execute("SELECT cycle, kind, point, t, value FROM predictions")) == [(10, "live", 1, 11, 1.0), (20, "hindcast", 1, 21, 2.0)]
    assert sorted(db.execute("SELECT cycle, kind FROM cycles")) == [(10, "live"), (20, "hindcast")]
    db.execute("INSERT INTO cycles (cycle, kind, recorded, made) VALUES (10, 'hindcast', 0, '')")  # same time, other kind: allowed
    db.commit()
    db.close()
    assert ledger.connect(path).execute("SELECT COUNT(*) FROM cycles").fetchone()[0] == 3  # connecting again changes nothing


def test_a_turbidity_gauge_is_scored_as_ssc_through_its_relation():
    # log10(SSC) = a log10(T) + b: with a = 1, b = log10(2), SSC = 2 T.
    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    db.execute("INSERT INTO points VALUES (1, 'delta', 'cdec', 'RVB', 'turbidity_ntu', 'ssc', 7, 'Rio Vista', ?)",
               ('{"a": 1.0, "b": 0.3010299956639812}',))
    c0 = 1000 * HOUR
    db.execute("INSERT INTO predictions (cycle, point, t, value) VALUES (?,?,?,?)", (c0, 1, c0 + HOUR, 30.0))
    db.execute("INSERT INTO cycles (cycle, recorded, made) VALUES (?,?,?)", (c0, 0, ""))
    store = Store()
    store.put_values("cdec", "RVB", "turbidity_ntu", "NTU", [Value(c0 + HOUR, 20.0, None)])
    got = ledger.score(db, store, now=c0 + 2 * HOUR)
    g = got["groups"][0]
    assert g["parameter"] == "ssc (from turbidity_ntu)" and abs(g["mean_misfit"] - 10.0) < 1e-6  # 40 measured less 30


def test_a_ledger_without_relations_gains_the_column(tmp_path):
    p = tmp_path / "old.sqlite"
    old = sqlite3.connect(p)
    old.executescript(ledger.SCHEMA.replace(" name TEXT, relation TEXT,", " name TEXT,")
                     .replace("field, element, relation)", "field, element)"))
    old.close()
    db = ledger.connect(p)
    assert "relation" in [r[1] for r in db.execute("PRAGMA table_info(points)")]


def test_the_source_model_is_scored_beside_ours_where_kept():
    # A correction must beat the source it corrects (#103): ours 1 off, the source 2 off.
    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    db.execute("INSERT INTO points VALUES (1, 'bay', 'noaa', 'S', 'water_temperature', 'temperature', 3, 'Station', NULL)")
    c0 = 1000 * HOUR
    db.executemany("INSERT INTO predictions (cycle, point, t, value, source) VALUES (?,?,?,?,?)", [
        (c0, 1, c0 + 1 * HOUR, 15.0, 16.0), (c0, 1, c0 + 2 * HOUR, 15.0, None)])
    db.execute("INSERT INTO cycles (cycle, recorded, made) VALUES (?,?,?)", (c0, 0, ""))
    store = Store()
    store.put_values("noaa", "S", "water_temperature", "degC",
                     [Value(c0, 14.0, None), Value(c0 + HOUR, 14.0, None), Value(c0 + 2 * HOUR, 14.0, None)])
    d = ledger.by_lead_day(db, store, now=c0 + 3 * HOUR)[0]
    assert d["model"]["n"] == 2 and d["source_model"]["n"] == 1 and d["source_model"]["bias"] == 2.0
    assert d["skill_vs_source"] == 0.5  # on the one pair both have: 1 - 1/2
    f = ledger.forecast_days(db, store, now=c0 + 3 * HOUR)
    r = dict(zip(f["columns"], f["rows"][0]))
    assert r["source_n"] == 1 and r["source_rmse"] == 2.0 and r["skill_vs_source"] == 0.5


def test_a_ledger_without_the_source_column_gains_it(tmp_path):
    p = tmp_path / "old.sqlite"
    old = sqlite3.connect(str(p))
    old.executescript(ledger.SCHEMA.replace("    source REAL,\n", ""))
    old.execute("INSERT INTO predictions (cycle, kind, point, t, value) VALUES (1, 'live', 1, 2, 3.0)")
    old.commit()
    old.close()
    db = ledger.connect(p)
    _assert_point_index(db)
    assert db.execute("SELECT value, source FROM predictions").fetchall() == [(3.0, None)]


def test_climatology_is_a_baseline_once_the_store_holds_years_of_record():
    # #132: each day of the year's mean over earlier years, from readings before the window only.
    db = sqlite3.connect(":memory:")
    db.executescript(ledger.SCHEMA)
    db.execute("INSERT INTO points VALUES (1, 'river', 'usgs', 'G', 'discharge', 'flow', 3, 'Gauge', NULL)")
    c0 = 1_800_000_000  # 2027-01-15
    db.execute("INSERT INTO cycles (cycle, recorded, made) VALUES (?,?,?)", (c0, 0, ""))
    db.execute("INSERT INTO predictions (cycle, point, t, value) VALUES (?,?,?,?)", (c0, 1, c0 + HOUR, 100.0))
    store = Store()
    store.put_values("usgs", "G", "discharge", "m3/s", [Value(c0 - 600, 95.0, None), Value(c0 + HOUR, 104.0, None)])
    now = c0 + 40 * HOUR
    assert "skill_vs_climatology" not in ledger.by_lead_day(db, store, now)[0]  # no years of record: no climatology
    assert ledger.climatology(store, "usgs", "G", "discharge", c0) is None
    year = 365 * 86_400
    store.put_values("usgs", "G", "discharge", "m3/s",
                     [Value(c0 - k * year + h * HOUR, 80.0 + 4 * k, None) for k in (1, 2, 3) for h in range(-48, 48, 6)])
    clim = ledger.climatology(store, "usgs", "G", "discharge", c0 - 31 * 86_400)
    assert clim is not None and abs(clim[ledger._day_of_year(c0)] - 88.0) < 1e-9
    d = ledger.by_lead_day(db, store, now)[0]
    assert d["climatology"]["bias"] == -16.0  # 88 against 104
    assert d["skill_vs_climatology"] == 1 - 4.0 / 16.0
    rows = store.daily_means("usgs", "G", "discharge", c0 - 2 * 86_400, c0 + 2 * 86_400, 8 * HOUR)
    assert [n for _, _, n in rows][-1] >= 1 and all((t - 8 * HOUR) % 86_400 == 0 for t, _, _ in rows)
