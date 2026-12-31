"""Service clocks, correction visibility and replay of a rolling station file."""

from contextlib import closing
import sqlite3
from types import SimpleNamespace

import pytest

import fdmr_store
from fdmr_adapters import ndbc
from fdmr_runner import baseline_archive
from fdmr_store import Store, Value

KEY = ("ndbc", "A", "water_temperature")


@pytest.fixture
def clock(monkeypatch):
    clock = SimpleNamespace(now=100)
    monkeypatch.setattr(fdmr_store, "time", SimpleNamespace(time=lambda: clock.now))
    return clock


def write(store, readings):
    return store.put_rolling(*KEY[:2], {KEY[2]: ("degC", readings)})


def has_refresh(store):
    return store._db.execute("SELECT count(*) FROM sqlite_master WHERE name='obs_refresh'").fetchone()[0]


def test_old_file_and_two_connections(tmp_path, clock):
    path = tmp_path / "weather.sqlite"
    with closing(Store(path)) as old:
        old.put_values(*KEY, "degC", [Value(10, 8.), Value(20, 9.)])
        assert not has_refresh(old)
    with closing(Store(path)) as reader, closing(Store(path)) as writer:
        assert reader.latest(*KEY) == (20, 100)
        assert write(writer, []) == 0 and not has_refresh(reader)
        clock.now = 120
        # A partial re-download from before the current endpoint cannot refresh it.
        write(writer, [Value(10, 8.)])
        assert reader.latest(*KEY) == (20, 100)
        clock.now = 150
        write(writer, [Value(20, 9.), Value(10, 8.)])
        assert reader.latest(*KEY) == (20, 150)
    with closing(Store(path)) as reopened:
        assert reopened.latest(*KEY) == (20, 150)
        clock.now = 190
        write(reopened, [Value(10, 6.)])
        assert reopened.latest(*KEY) == (20, 150)
        assert reopened.snapshot_values(*KEY, 0, 30, 140) == [(20, 9., None, 100)]
        assert reopened.snapshot_values(*KEY, 0, 30, 190) == [(10, 6., None, 190), (20, 9., None, 100)]


def test_receipts_follow_each_version_in_order(clock):
    with closing(Store()) as store:
        def feed():
            yield Value(30, None)
            clock.now = 120
            yield Value(20, 5.)

        assert write(store, feed()) == 2
        clock.now = 140
        assert write(store, [Value(30, None), Value(20, 5.)]) == 2
        assert store.latest(*KEY) == (30, 140)
        assert store.snapshot_values(*KEY, 0, 40, 119) == []
        assert store.snapshot_values(*KEY, 0, 40, 120) == [(20, 5., None, 120)]
        clock.now = 160
        write(store, [Value(20, 9.), Value(20, 5.), Value(30, 6.)])
        assert store.snapshot_values(*KEY, 0, 40, 159) == []
        assert store.snapshot_values(*KEY, 0, 40, 160) == [(20, 5., None, 160), (30, 6., None, 160)]
        clock.now = 165
        write(store, [Value(30, None)])
        assert store.values(*KEY, 20, 40) == [Value(20, 5.), Value(30, None)]
        assert store.latest(*KEY) == (30, 165)


def test_tagged_issues_and_conventional_writes_keep_their_own_clocks(clock):
    tags = ("cnrfc", "A", "discharge")
    state = ("cdec", "GZL", "specific_conductance")
    with closing(Store()) as store:
        write(store, [Value(20, 3.)])
        with pytest.raises(ValueError, match="untagged"):
            write(store, [Value(20, 4.), Value(10, 6., "tag")])
        assert store.latest(*KEY) == (20, 100)
        store.put_values(*tags, "m3/s", [Value(10, 1., "old"), Value(20, 2., "new")])
        store.put_values(*state, "uS/cm", [Value(10, 300.)])
        clock.now = 200
        store.put_values(*tags, "m3/s", [Value(10, 1., "old")])
        store.put_values(*state, "uS/cm", [Value(10, 300.)])
        assert store.latest(*tags, qualifier="old") == (10, 200)
        assert store.latest(*tags, qualifier="new") == store.latest(*tags) == (20, 100)
        assert store.latest(*tags, qualifier="none") is None
        assert store.snapshot_values(*state, 0, 20, 199) == []
        store.put_values(*KEY, "degC", [Value(20, 3., "revised")])
        assert store.latest(*KEY) == (20, 200)
        clock.now = 240
        write(store, [Value(20, 3.)])
        assert store.snapshot_values(*KEY, 0, 30, 239) == []


def test_contact_failure_rolls_back_correction(clock):
    with closing(Store()) as store:
        write(store, [Value(10, 6.)])
        store._db.execute("""CREATE TRIGGER reject_update BEFORE UPDATE ON obs_refresh
                            BEGIN SELECT RAISE(ABORT, 'failed clock'); END""")
        clock.now = 140
        with pytest.raises(sqlite3.IntegrityError, match="failed clock"):
            write(store, [Value(10, 7.)])
        assert store.latest(*KEY) == (10, 100)
        assert store.snapshot_values(*KEY, 0, 20, 150) == [(10, 6., None, 100)]


@pytest.mark.parametrize(("fetch", "sensor"), [("fetch", "OTMP"), ("fetch_met", "WTMP")])
def test_adapter_keeps_historical_eligibility_and_frozen_baseline(clock, fetch, sensor):
    lines = [f"#YY MM DD hh mm {sensor}", "2026 11 26 07 15 12.8"]
    issue = ndbc.parse(lines, ndbc.MET_COLUMNS if fetch == "fetch_met" else ndbc.COLUMNS)[KEY[2]][0].t + 100
    point = dict(zip(("source", "site", "parameter"), KEY))
    with closing(Store()) as store:
        get = getattr(ndbc.NdbcAdapter(store, get_lines=lambda url: lines), fetch)
        clock.now = issue-20
        assert get("A") == 1
        fixed = baseline_archive.capture(store, point, {}, issue, issue)
        clock.now = issue+60
        assert get("A") == 1
        assert store.latest(*KEY) == (issue-100, issue+60)
        assert baseline_archive.capture(store, point, {}, issue, issue) == fixed
        clock.now = issue+90
        lines[1] = "2026 11 26 07 15 14.0"
        get("A")
        assert baseline_archive.capture(store, point, {}, issue, issue)["persistence"] is None
        assert baseline_archive.predict(fixed, issue+3600, issue)[0] == 12.8
        assert store.snapshot_values(*KEY, 0, issue, clock.now) == [(issue-100, 14., None, clock.now)]


def test_rollback_all_columns_if_one_field_has_changed_units(clock):
    with closing(Store()) as store:
        fields = {"air_pressure": ("hPa", [Value(50, 996.)]), "air_temperature": ("degC", [Value(50, 11.)])}
        assert store.put_rolling(*KEY[:2], fields) == 2
        clock.now = 210
        fields = {"air_pressure": ("hPa", [Value(50, 1001.)]), "air_temperature": ("degF", [Value(50, 52.)])}
        with pytest.raises(ValueError, match="is stored"):
            store.put_rolling(*KEY[:2], fields)
        for name, original in [("air_pressure", 996.), ("air_temperature", 11.)]:
            assert store.latest(*KEY[:2], name) == (50, 100)
            assert store.snapshot_values(*KEY[:2], name, 0, 90, 212) == [(50, original, None, 100)]


def test_decoded_file_uses_one_transaction_and_preserves_missing_columns(clock):
    lines = ["#YY MM DD hh mm ATMP PRES", "2026 11 26 07 15 12.8 998.4"]
    with closing(Store()) as store:
        get = ndbc.NdbcAdapter(store, get_lines=lambda url: lines).fetch_met
        log = []
        store._db.set_trace_callback(log.append)
        assert get("A") == 2 and log.count("COMMIT") == 1
        assert store.latest(*KEY[:2], "air_pressure")[1] == 100
        clock.now = 230
        lines[1] = "2026 11 26 07 15 12.8 MM"
        assert get("A") == 1 and log.count("COMMIT") == 2
        assert store.latest(*KEY[:2], "air_temperature")[1] == 230
        assert store.latest(*KEY[:2], "air_pressure")[1] == 100
        lines[:] = ["#YY MM DD hh mm UNMAPPED", "2026 11 26 07 15 77"]
        assert get("A") == 0 and log.count("COMMIT") == 2


def test_repeated_checks_do_not_probe_an_installed_schema_again(clock):
    with closing(Store()) as store:
        write(store, [Value(10, 6.)])
        statements = []
        store._db.set_trace_callback(statements.append)
        for i in range(3):
            clock.now += 10
            write(store, [Value(10, 6.)])
            assert store.latest(*KEY) == (10, clock.now)
        assert sum("sqlite_master" in sql for sql in statements) <= 1
        assert store.snapshot_values(*KEY, 0, 11, 100) == [(10, 6., None, 100)]


def test_two_buoy_products_share_a_temperature_without_losing_a_correction(clock):
    ocean = ["#YY MM DD hh mm OTMP", "2026 11 26 07 15 10.5"]
    weather = ["#YY MM DD hh mm WTMP", "2026 11 26 07 15 10.5"]
    t = ndbc.parse(ocean)[KEY[2]][0].t
    with closing(Store()) as store:
        adapter = ndbc.NdbcAdapter(store, get_lines=lambda url: ocean if url.endswith(".ocean") else weather)
        clock.now = t+10
        adapter.fetch("A")
        clock.now = t+20
        adapter.fetch_met("A")
        assert store.latest(*KEY) == (t, t+20)
        assert store.snapshot_values(*KEY, t, t+1, t+12) == [(t, 10.5, None, t+10)]
        weather[1] = "2026 11 26 07 15 10.8"
        clock.now = t+30
        adapter.fetch_met("A")
        assert store.snapshot_values(*KEY, t, t+1, t+29) == []
        assert store.snapshot_values(*KEY, t, t+1, t+30) == [(t, 10.8, None, t+30)]
        clock.now = t+40
        adapter.fetch("A")
        assert store.snapshot_values(*KEY, t, t+1, t+39) == []
        assert store.snapshot_values(*KEY, t, t+1, t+40) == [(t, 10.5, None, t+40)]
