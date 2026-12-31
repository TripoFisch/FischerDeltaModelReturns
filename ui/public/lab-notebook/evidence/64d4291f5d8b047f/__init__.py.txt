"""The local data store (specification section 6.2).

Every fetched value is kept, with its source and the time it was fetched, so a
source outage degrades the forecast instead of stopping it. Values are stored
in SI units. Times are seconds since 1970-01-01 UTC.

The store depends on nothing else in the project; data adapters depend only on it.
"""

from __future__ import annotations

import functools
import math
import sqlite3
import threading
import time
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import astuple, dataclass
from pathlib import Path

_UPSERT = (
    "INSERT INTO obs (series_id, t, value, qualifier, fetched_at) VALUES (?,?,?,?,?) "
    "ON CONFLICT (series_id, t) DO UPDATE SET value=excluded.value, "
    "qualifier=excluded.qualifier, fetched_at=excluded.fetched_at"
)
# Compare NULLs too. A correction back to a previous value starts a new receipt.
_UPSERT_CHANGED = _UPSERT + " WHERE obs.value IS NOT excluded.value OR obs.qualifier IS NOT excluded.qualifier"

SCHEMA = """
CREATE TABLE IF NOT EXISTS series (
    id        INTEGER PRIMARY KEY,
    source    TEXT NOT NULL,
    site      TEXT NOT NULL,
    parameter TEXT NOT NULL,
    unit      TEXT NOT NULL,
    UNIQUE (source, site, parameter)
);
CREATE TABLE IF NOT EXISTS obs (
    series_id  INTEGER NOT NULL REFERENCES series(id),
    t          INTEGER NOT NULL,
    value      REAL,
    qualifier  TEXT,
    fetched_at INTEGER NOT NULL,
    PRIMARY KEY (series_id, t)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS channel_measurements (
    source     TEXT NOT NULL,
    site       TEXT NOT NULL,
    t          INTEGER NOT NULL,
    flow       REAL NOT NULL,   -- m3/s
    area       REAL,            -- m2
    width      REAL,            -- m
    velocity   REAL,            -- m/s
    fetched_at INTEGER NOT NULL,
    PRIMARY KEY (source, site, t)
);
-- Signed field sections, including successive dated corrections of one feature.
-- Never infer a section key from the station clock or field visit alone.
CREATE TABLE IF NOT EXISTS channel_components (
    source TEXT NOT NULL, site TEXT NOT NULL,
    feature_id TEXT NOT NULL, modified_utc TEXT NOT NULL,
    t INTEGER NOT NULL, observed_utc TEXT NOT NULL,
    field_visit_id TEXT, measurement_number TEXT, channel_name TEXT,
    offset_m REAL, direction TEXT, method TEXT, instrument TEXT,
    flow REAL, area REAL, width REAL, velocity REAL,
    fetched_at INTEGER NOT NULL,
    PRIMARY KEY (source, site, feature_id, modified_utc)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS channel_component_times ON channel_components(source, site, t);
-- Before the first component refresh, save any row created by an older store.
-- If a second arm arrives later, recover the original calibration unchanged.
CREATE TABLE IF NOT EXISTS channel_originals (
    source TEXT NOT NULL, site TEXT NOT NULL, t INTEGER NOT NULL,
    flow REAL NOT NULL, area REAL, width REAL, velocity REAL, fetched_at INTEGER NOT NULL,
    PRIMARY KEY (source, site, t)
) WITHOUT ROWID;
"""


@dataclass(frozen=True)
class Value:
    t: int
    value: float | None
    qualifier: str | None = None


@dataclass(frozen=True)
class ChannelMeasurement:
    t: int
    flow: float
    area: float | None
    width: float | None
    velocity: float | None


@dataclass(frozen=True)
class ChannelComponent:
    """One provider feature in SI, with its field link and section location.

    Times retain fractional seconds in fixed-width UTC ISO format. An empty
    modification clock denotes an undated version, never a guessed revision.
    A missing signed discharge is not zero.
    """

    feature_id: str
    modified_utc: str
    t: int
    observed_utc: str
    field_visit_id: str | None
    measurement_number: str | None
    channel_name: str | None
    offset_m: float | None
    direction: str | None
    method: str | None
    instrument: str | None
    flow: float | None
    area: float | None
    width: float | None
    velocity: float | None

    @property
    def identity(self) -> tuple:
        return self.t, self.observed_utc, self.field_visit_id, self.measurement_number


def _active_sections(revisions: dict[str, dict[str, ChannelComponent]], touched: set[int]):
    """Latest revision per feature at each station clock in this refresh."""
    groups = defaultdict(list)
    for versions in revisions.values():
        current = versions[max(versions)]
        if current.t in touched:
            groups[current.t].append(current)
    return groups


def _locked(method):
    """Run a store method holding the store's lock: one connection, shared
    safely by the threads that fetch different sources side by side."""

    @functools.wraps(method)
    def run(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)

    return run


class Store:
    """A local store of time series and channel measurements, in one SQLite
    file. Safe to share between threads: every call holds the store's lock."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = Path(path)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.executescript(SCHEMA)
        self._refresh_known = False

    @property
    def folder(self) -> Path | None:
        """The folder holding the store's file, where the runner keeps its
        files beside it (caches, archives, its accounts); None for a store
        held in memory, which has none."""
        return None if self.path.name == ":memory:" else self.path.parent

    @_locked
    def close(self) -> None:
        self._db.close()

    @_locked
    def _series_id(self, source: str, site: str, parameter: str, unit: str) -> int:
        row = self._db.execute(
            "SELECT id, unit FROM series WHERE source=? AND site=? AND parameter=?",
            (source, site, parameter),
        ).fetchone()
        if row:
            if row[1] != unit:
                raise ValueError(f"{source}/{site}/{parameter} is stored in {row[1]}, not {unit}")
            return row[0]
        cur = self._db.execute(
            "INSERT INTO series (source, site, parameter, unit) VALUES (?,?,?,?)",
            (source, site, parameter, unit),
        )
        return int(cur.lastrowid)

    @_locked
    def put_values(self, source: str, site: str, parameter: str, unit: str, values: Iterable[Value]) -> int:
        """Store values, replacing any already held for the same times (later revisions win).
        Returns how many were written."""
        sid = self._series_id(source, site, parameter, unit)
        now = int(time.time())
        rows = [(sid, v.t, v.value, v.qualifier, now) for v in values]
        with self._db:
            self._db.executemany(_UPSERT, rows)
        return len(rows)

    @_locked
    def put_rolling(self, source: str, site: str, fields: dict[str, tuple[str, Iterable[Value]]]) -> int:
        """Store one untagged station file atomically. Return samples accepted, including repeats.

        Each field supplies its unit and readings. Retain a reading's first receipt
        until it changes. Keep a separate refresh clock for the newest target.
        Tagged forecasts and other feeds continue to use put_values.
        """
        batch = {p: (unit, list(vs)) for p, (unit, vs) in fields.items()}
        if any(v.qualifier is not None for _, vs in batch.values() for v in vs):
            raise ValueError("rolling files require untagged samples")
        endpoints = []
        count = 0
        now = int(time.time())
        with self._db:
            for p, (unit, values) in batch.items():
                if not values:
                    continue
                sid = self._series_id(source, site, p, unit)
                rows = [(sid, v.t, v.value, None, now) for v in values]
                self._db.executemany(_UPSERT_CHANGED, rows)
                endpoints.append((sid, max(v.t for v in values), now))
                count += len(rows)
            if endpoints:
                # Leave old archives alone on open. Install this table only on
                # the first rolling write and commit both clocks together.
                self._db.execute(
                    "CREATE TABLE IF NOT EXISTS obs_refresh (series_id INTEGER PRIMARY KEY REFERENCES series(id), "
                    "t INTEGER NOT NULL, refreshed_at INTEGER NOT NULL)"
                )
                self._db.executemany(
                    "INSERT INTO obs_refresh (series_id, t, refreshed_at) VALUES (?,?,?) "
                    "ON CONFLICT (series_id) DO UPDATE SET t=excluded.t, refreshed_at=excluded.refreshed_at "
                    "WHERE excluded.t>=obs_refresh.t", endpoints,
                )
        return count

    @_locked
    def values(self, source: str, site: str, parameter: str, start: int, end: int, present: bool = False) -> list[Value]:
        """Values with start <= t < end, in time order; with `present`, only
        those that hold a value (not None)."""
        return [
            Value(t, v, q)
            for t, v, q in self._db.execute(
                "SELECT o.t, o.value, o.qualifier FROM obs o JOIN series s ON s.id = o.series_id "
                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t >= ? AND o.t < ?"
                + (" AND o.value IS NOT NULL" if present else "") + " ORDER BY o.t",
                (source, site, parameter, start, end),
            )
        ]

    @_locked
    def snapshot_values(self, source: str, site: str, parameter: str, start: int,
                        end: int, available_by: int) -> list[tuple[int, float, str | None, int]]:
        """Current stored versions with their receipt times, for an issuance snapshot.

        This does not reconstruct overwritten history. Call while recording a
        new forecast, then retain the returned values independently of revisions.
        Both observation time [start,end) and write-time availability are checked.
        """
        return self._db.execute(
            "SELECT o.t,o.value,o.qualifier,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? "
            "AND o.fetched_at<=? AND o.value IS NOT NULL ORDER BY o.t",
            (source, site, parameter, start, end, available_by),
        ).fetchall()

    @_locked
    def daily_means(self, source: str, site: str, parameter: str, start: int, end: int, offset: int = 0) -> list[tuple[int, float, int]]:
        """Each day's mean of the values with start <= t < end: (the day's first
        second, its mean, how many values), in time order. A day starts at
        midnight `offset` seconds after UTC's (8 hours: Pacific Standard Time)."""
        rows = self._db.execute(
            "SELECT (o.t - ?) / 86400 AS d, AVG(o.value), COUNT(o.value) FROM obs o JOIN series s ON s.id = o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t >= ? AND o.t < ? AND o.value IS NOT NULL "
            "GROUP BY d ORDER BY d",
            (offset, source, site, parameter, start, end),
        ).fetchall()
        return [(int(d) * 86400 + offset, float(v), int(n)) for d, v, n in rows]

    @_locked
    def last_value(self, source: str, site: str, parameter: str, start: int, end: int) -> Value | None:
        """The latest value with start <= t < end that holds a value (not None), or None."""
        row = self._db.execute(
            "SELECT o.t, o.value, o.qualifier FROM obs o JOIN series s ON s.id = o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t >= ? AND o.t < ? AND o.value IS NOT NULL "
            "ORDER BY o.t DESC LIMIT 1",
            (source, site, parameter, start, end),
        ).fetchone()
        return Value(*row) if row else None

    @_locked
    def unit(self, source: str, site: str, parameter: str) -> str | None:
        row = self._db.execute(
            "SELECT unit FROM series WHERE source=? AND site=? AND parameter=?", (source, site, parameter)
        ).fetchone()
        return row[0] if row else None

    @_locked
    def latest(self, source: str, site: str, parameter: str, *, qualifier: str | None = None) -> tuple[int, int] | None:
        """(latest target, last refresh of that target), optionally within one tagged issue.

        A repeat fetch can advance this clock. Only the observation's receipt
        is evidence of availability in snapshot_values.
        """
        match = " AND o.qualifier=?" if qualifier is not None else ""
        args = (source, site, parameter)
        contact = ""
        timestamp = "o.fetched_at"
        # Only a positive result is stable. Another connection may install
        # the optional table after this reader opens a legacy store.
        if qualifier is None and not self._refresh_known:
            self._refresh_known = self._db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='obs_refresh'"
            ).fetchone() is not None
        if qualifier is None and self._refresh_known:
            contact = "LEFT JOIN obs_refresh c ON c.series_id=o.series_id AND c.t=o.t AND o.qualifier IS NULL "
            timestamp = "max(o.fetched_at,coalesce(c.refreshed_at,o.fetched_at))"
        row = self._db.execute(
            f"SELECT o.t, {timestamp} FROM obs o JOIN series s ON s.id = o.series_id "
            + contact + "WHERE s.source=? AND s.site=? AND s.parameter=?" + match + " ORDER BY o.t DESC LIMIT 1",
            (*args, qualifier) if match else args,
        ).fetchone()
        return (row[0], row[1]) if row else None

    @_locked
    def time_bounds(self, source: str, site: str, parameter: str) -> tuple[int, int] | None:
        """First and last stored timestamps, including rows with missing values.

        The fetch planner only needs the two endpoints. Read both in one
        snapshot using opposite ends of the (series_id, t) key. Combining
        MIN, MAX and COUNT would scan the entire history under the store lock.
        """
        row = self._db.execute(
            "SELECT (SELECT t FROM obs WHERE series_id = s.id ORDER BY t LIMIT 1), "
            "(SELECT t FROM obs WHERE series_id = s.id ORDER BY t DESC LIMIT 1) "
            "FROM series s WHERE s.source=? AND s.site=? AND s.parameter=?",
            (source, site, parameter),
        ).fetchone()
        return row if row and row[0] is not None else None

    @_locked
    def coverage(self, source: str, site: str, parameter: str) -> tuple[int, int, int] | None:
        """(first time, last time, number of values) held for a series, or None."""
        row = self._db.execute(
            "SELECT MIN(o.t), MAX(o.t), COUNT(*) FROM obs o JOIN series s ON s.id = o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=?",
            (source, site, parameter),
        ).fetchone()
        return (row[0], row[1], row[2]) if row and row[2] else None

    @_locked
    def put_channel_measurements(self, source: str, site: str, ms: Iterable[ChannelMeasurement]) -> int:
        """Explicit calibration imports keyed by time. For field sections use put_channel_components."""
        now = int(time.time())
        rows = [(source, site, m.t, m.flow, m.area, m.width, m.velocity, now) for m in ms]
        with self._db:
            # A direct import is an explicit calibration record. Preserve it
            # if the component reader subsequently encounters another arm.
            self._db.executemany(
                "INSERT OR REPLACE INTO channel_originals SELECT ?,?,?,?,?,?,?,? "
                "WHERE EXISTS (SELECT 1 FROM channel_components WHERE source=? AND site=? AND t=?)",
                (row + row[:3] for row in rows),
            )
            self._write_measurements(rows)
        return len(rows)

    def _write_measurements(self, rows):
        self._db.executemany(
            "INSERT INTO channel_measurements (source, site, t, flow, area, width, velocity, fetched_at) "
            "VALUES (?,?,?,?,?,?,?,?) "
            "ON CONFLICT (source, site, t) DO UPDATE SET flow=excluded.flow, area=excluded.area, "
            "width=excluded.width, velocity=excluded.velocity, fetched_at=excluded.fetched_at",
            rows,
        )

    @_locked
    def channel_measurements(self, source: str, site: str) -> list[ChannelMeasurement]:
        """Calibration rows. Use channel_components to inspect actual sections.

        Existing rows may predate component storage. Their origin cannot be
        inferred from a station clock. See ambiguous_channel_times after refresh.
        """
        return [
            ChannelMeasurement(*r)
            for r in self._db.execute(
                "SELECT t, flow, area, width, velocity FROM channel_measurements "
                "WHERE source=? AND site=? ORDER BY t",
                (source, site),
            )
        ]

    @_locked
    def channel_components(self, source: str, site: str, *, history: bool = False) -> list[ChannelComponent]:
        """Return distinct signed sections in clock and feature order.

        Request history to include superseded revisions for audit only.
        """
        rows = self._db.execute(
            "SELECT feature_id, modified_utc, t, observed_utc, field_visit_id, measurement_number, "
            "channel_name, offset_m, direction, method, instrument, flow, area, width, velocity "
            "FROM channel_components WHERE source=? AND site=? ORDER BY t, feature_id, modified_utc",
            (source, site),
        )
        records = [ChannelComponent(*row) for row in rows]
        if history:
            return records
        return list({r.feature_id: r for r in records}.values())

    @_locked
    def ambiguous_channel_times(self, source: str, site: str) -> list[int]:
        """Clocks with multiple sections. Any calibration row here is legacy."""
        return [
            t for (t,) in self._db.execute(
                "SELECT t FROM channel_components WHERE source=? AND site=? "
                "GROUP BY t HAVING COUNT(DISTINCT feature_id)>1 ORDER BY t",
                (source, site),
            )
        ]

    @_locked
    def put_channel_components(self, source: str, site: str, sections: Iterable[ChannelComponent]) -> int:
        """Atomically ingest a complete fetch. Count distinct features, not revisions.

        A visit can contain several measurements. A simultaneous survey can
        contain several sections. Only an unambiguous measured section can
        refresh the calibration table. Preserve the previous baseline otherwise.
        """
        batch = list(sections)
        if not batch:
            return 0
        now = int(time.time())
        with self._db:
            # Acquire SQLite's writer lock before reading the previous snapshot.
            self._db.execute("BEGIN IMMEDIATE")
            touched = {r.t for r in batch}
            revisions = defaultdict(dict)
            for r in self.channel_components(source, site, history=True):
                revisions[r.feature_id][r.modified_utc] = r
            previous = _active_sections(revisions, touched)
            pending = []
            for r in batch:
                if not r.feature_id or any(
                    v is not None and not math.isfinite(v) for v in (r.flow, r.area, r.width, r.velocity, r.offset_m)
                ):
                    raise ValueError("invalid channel component")
                versions = revisions[r.feature_id]
                if versions:
                    if next(iter(versions.values())).identity != r.identity:
                        raise ValueError("channel feature changed field identity")
                    if r.modified_utc in versions:
                        if versions[r.modified_utc] != r:
                            raise ValueError("conflicting channel revision")
                        continue
                    if not r.modified_utc or "" in versions:
                        raise ValueError("unknown channel revision order")
                versions[r.modified_utc] = r
                pending.append((source, site, *astuple(r), now))

            self._db.executemany(
                "INSERT OR IGNORE INTO channel_originals "
                "SELECT source, site, t, flow, area, width, velocity, fetched_at FROM channel_measurements AS m "
                "WHERE source=? AND site=? AND t=? AND NOT EXISTS "
                "(SELECT 1 FROM channel_components c WHERE c.source=m.source AND c.site=m.site AND c.t=m.t)",
                ((source, site, t) for t in touched),
            )
            self._db.executemany("INSERT INTO channel_components VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", pending)
            projected = []
            for t, group in _active_sections(revisions, touched).items():
                r = group[0]
                if len(group) == 1 and r.flow is not None:
                    projected.append((source, site, t, r.flow, r.area, r.width, r.velocity, now))
                elif len(previous[t]) == 1 and previous[t][0].flow is not None:
                    # Only undo a previously generated singleton. Never delete
                    # and reinsert an untouched legacy record on a mixed fetch.
                    key = (source, site, t)
                    original = self._db.execute(
                        "SELECT * FROM channel_originals WHERE source=? AND site=? AND t=?", key,
                    ).fetchone()
                    if original:
                        projected.append(original)
                    else:
                        old = previous[t][0]
                        self._db.execute(
                            "DELETE FROM channel_measurements WHERE source=? AND site=? AND t=? "
                            "AND flow IS ? AND area IS ? AND width IS ? AND velocity IS ?",
                            (*key, old.flow, old.area, old.width, old.velocity),
                        )
            self._write_measurements(projected)
        return len({r.feature_id for r in batch})
