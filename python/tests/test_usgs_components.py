"""Signed, repeatable channel imports. Only manufactured responses are used."""

import sqlite3
from itertools import permutations

import pytest
from fdmr_adapters.units import CFS, FT, iso_utc
from fdmr_adapters.usgs import UsgsAdapter
from fdmr_store import ChannelMeasurement, Store

STATION = ("usgs", "42")
CLOCK = "2000-01-01T00:00:00.125Z"
T = iso_utc(CLOCK)


def section(key="main", discharge="24", **overrides):
    props = {
        "id": key,
        "monitoring_location_id": "USGS-42",
        "time": CLOCK,
        "last_modified": "2001-03-07T13:00:00.3Z",
        "field_visit_id": "trip-a",
        "measurement_number": "07",
        "channel_name": key,
        "channel_location_direction": "Upstream",
        "channel_location_distance": "100",
        "channel_location_distance_unit": "ft",
        "channel_flow": discharge,
        "channel_flow_unit": "ft^3/s",
        "channel_velocity": "-2" if discharge and float(discharge) < 0 else "2",
        "channel_velocity_unit": "ft/s",
        "channel_area": "12",
        "channel_area_unit": "ft^2",
        "channel_width": "6",
        "channel_width_unit": "ft",
    }
    return {"id": key, "properties": props | overrides}


class Pages:
    def __init__(self, pages):
        self.remaining = list(pages)

    def get_json(self, url):
        page = self.remaining.pop(0)
        if page is None:
            raise OSError("page failed")
        links = [{"rel": "next", "href": "fixture://next"}] if self.remaining else []
        return {"features": page, "links": links}


def refresh(store, *pages):
    return UsgsAdapter(store, Pages(pages)).fetch_channel_measurements(STATION[1])


def snapshot(store):
    return (
        store.channel_components(*STATION, history=True),
        store.channel_measurements(*STATION),
        store.ambiguous_channel_times(*STATION),
    )


def test_permutations_pages_overlap_and_repeat_sweeps():
    arms = [
        section(),
        section("pond", "-24", channel_location_distance=None),
        section("road", "6", channel_location_direction="Downstream"),
        section("again", "15", time="2000-01-01T00:01:00Z"),
    ]
    expected = None
    for order in permutations(arms):
        store = Store()
        assert refresh(store, order[:3], order[1:]) == 4
        assert refresh(store, order[::-1]) == 4
        current = snapshot(store)
        if expected is None:
            expected = current
        assert current == expected
        store.close()
    records, calibration, ambiguous = expected
    assert [r.channel_name for r in records] == ["main", "pond", "road", "again"]
    assert {(r.field_visit_id, r.measurement_number) for r in records} == {("trip-a", "07")}
    assert records[0].offset_m == pytest.approx(100 * FT)
    assert records[0].observed_utc == "2000-01-01T00:00:00.125000+00:00"
    assert records[1].offset_m is None
    assert records[1].flow == pytest.approx(-24 * CFS)
    assert records[1].velocity == pytest.approx(-2 * FT)
    assert records[2].direction == "Downstream"
    assert ambiguous == [T]
    assert calibration == [ChannelMeasurement(T + 60, 15 * CFS, 12 * FT**2, 6 * FT, 2 * FT)]


@pytest.mark.parametrize("original", [False, True])
@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("separate", [False, True])
def test_late_parallel_arm_and_older_database(tmp_path, original, reverse, separate):
    path = tmp_path / "legacy.sqlite"
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TABLE channel_measurements(source TEXT,site TEXT,t INTEGER,flow REAL,"
        "area REAL,width REAL,velocity REAL,fetched_at INTEGER, PRIMARY KEY(source,site,t))"
    )
    old = (*STATION, T, 30.0, 16.0, 9.0, None, 123)
    if original:
        db.execute("INSERT INTO channel_measurements VALUES (?,?,?,?,?,?,?,?)", old)
    db.execute("INSERT INTO channel_measurements VALUES (?,?,?,?,?,?,?,?)", ("usgs", "99", *old[2:]))
    db.commit()
    db.close()
    store = Store(path)
    assert store.channel_components(*STATION) == []
    arms = [section(), section("overflow", "10")]
    if reverse:
        arms.reverse()
    if separate:
        refresh(store, arms[:1])
        assert len(store.channel_measurements(*STATION)) == 1
        store.close()
        store = Store(path)
        refresh(store, arms[1:])
    else:
        refresh(store, arms)
    refresh(store, arms[::-1])
    refresh(store, arms[:1])
    store.close()
    store = Store(path)
    assert len(store.channel_components(*STATION)) == 2
    assert store.ambiguous_channel_times(*STATION) == [T]
    assert not store.ambiguous_channel_times("usgs", "99")
    store.close()
    db = sqlite3.connect(path)
    assert db.execute("SELECT * FROM channel_measurements WHERE site='42'").fetchall() == ([old] if original else [])
    assert db.execute("SELECT COUNT(*) FROM channel_measurements WHERE site='99'").fetchone() == (1,)
    db.close()


def test_explicit_import_survives_replay():
    store = Store()
    refresh(store, [section()])
    direct = ChannelMeasurement(T, 1.5, None, None, None)
    store.put_channel_measurements(*STATION, [direct])
    refresh(store, [section("overflow")])
    assert store.channel_measurements(*STATION) == [direct]


def test_separate_revisions_are_ordered_by_publication_clock():
    records = [
        section(),
        section(discharge="40", last_modified="2001-03-07T05:00:00.31-08:00"),
    ]
    for order in permutations(records):
        store = Store()
        assert refresh(store, order) == 1
        refresh(store, records[:1])
        assert store.ambiguous_channel_times(*STATION) == []
        assert len(store.channel_components(*STATION)) == 1
        assert len(store.channel_components(*STATION, history=True)) == 2
        assert store.channel_measurements(*STATION)[0].flow == pytest.approx(40 * CFS)
        store.close()


@pytest.mark.parametrize(
    "overrides",
    [
        {"channel_flow": "32"},
        {"last_modified": None},
        {"time": "2000-01-01T00:00:00.126Z"},
        {"time": "2000-01-01T00:00:00"},
        {"field_visit_id": "other"},
        {"measurement_number": "08"},
        {"monitoring_location_id": "USGS-99"},
        {"channel_location_distance_unit": "furlong"},
        {"channel_flow_unit": "gal/min"},
        {"channel_flow": "nan"},
    ],
)
def test_conflict_leaves_prior_snapshot_intact(overrides):
    store = Store()
    refresh(store, [section()])
    before = snapshot(store)
    bad = section()
    bad["properties"].update(overrides)
    with pytest.raises(ValueError):
        refresh(store, [section("new")], [bad])
    assert snapshot(store) == before


def test_failed_page_or_mismatched_id_leaves_no_partial_site():
    store = Store()
    with pytest.raises(OSError):
        refresh(store, [section()], None)
    bad = section() | {"id": "different"}
    with pytest.raises(ValueError):
        refresh(store, [section(), bad])
    assert snapshot(store) == ([], [], [])


def test_incomplete_flow_and_zero_are_distinct():
    store = Store()
    assert refresh(store, [section(discharge=None), section("zero", "0", time="2000-01-01T00:02:00Z")]) == 2
    assert [r.flow for r in store.channel_components(*STATION)] == [None, 0.0]
    assert [m.flow for m in store.channel_measurements(*STATION)] == [0.0]
    refresh(store, [section("same-clock", "22", field_visit_id="trip-b")])
    assert store.ambiguous_channel_times(*STATION) == [T]
    assert [m.flow for m in store.channel_measurements(*STATION)] == [0.0]


def test_sql_failure_rolls_back_projection_and_archive(tmp_path):
    path = tmp_path / "fail.sqlite"
    store = Store(path)
    old = ChannelMeasurement(T, 42, 12, 6, None)
    store.put_channel_measurements(*STATION, [old])
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TRIGGER test_failure BEFORE UPDATE ON channel_measurements "
        "BEGIN SELECT RAISE(ABORT, 'simulated write failure'); END"
    )
    with pytest.raises(sqlite3.IntegrityError):
        refresh(store, [section()])
    assert snapshot(store) == ([], [old], [])
    assert db.execute("SELECT COUNT(*) FROM channel_originals").fetchone() == (0,)
    db.close()
    store.close()


def test_revision_without_flow_retracts_only_a_generated_calibration():
    store = Store()
    original = section()
    missing = section(discharge=None, last_modified="2001-04-01T00:01:00Z")
    refresh(store, [original])
    refresh(store, [missing])
    assert len(store.channel_components(*STATION, history=True)) == 2
    assert store.channel_components(*STATION)[0].flow is None
    assert not store.channel_measurements(*STATION)
    refresh(store, [original])
    assert not store.channel_measurements(*STATION)


def test_undated_replay_restores_ids_and_empty_fetch_is_a_noop():
    store = Store()
    row = section(field_visit_id=204, measurement_number=3, last_modified=None)
    assert refresh(store, [row, row]) == refresh(store, [row]) == 1
    before = snapshot(store)
    a = before[0][0]
    assert a.field_visit_id == "204" and a.measurement_number == "3"
    assert refresh(store, []) == 0
    assert snapshot(store) == before
    with pytest.raises(ValueError, match="feature ID"):
        refresh(store, [section(key=None)])
    assert snapshot(store) == before
