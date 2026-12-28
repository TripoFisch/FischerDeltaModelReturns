"""The local data store (specification section 6.2).

Every fetched value is kept, with its source and the time it was fetched, so a
source outage degrades the forecast instead of stopping it. Values are stored
in SI units. Times are seconds since 1970-01-01 UTC.

The store depends on nothing else in the project; data adapters depend only on it.
"""

from __future__ import annotations

import functools
import sqlite3
import threading
import time
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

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
            self._db.executemany(
                "INSERT INTO obs (series_id, t, value, qualifier, fetched_at) VALUES (?,?,?,?,?) "
                "ON CONFLICT (series_id, t) DO UPDATE SET value=excluded.value, "
                "qualifier=excluded.qualifier, fetched_at=excluded.fetched_at",
                rows,
            )
        return len(rows)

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
        """Current stored versions with their write times, for an issuance snapshot.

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
        """(latest target, fetch time), optionally within one tagged issue."""
        match = " AND o.qualifier=?" if qualifier is not None else ""
        args = (source, site, parameter)
        row = self._db.execute(
            "SELECT o.t, o.fetched_at FROM obs o JOIN series s ON s.id = o.series_id "
            "WHERE s.source=? AND s.site=? AND s.parameter=?" + match + " ORDER BY o.t DESC LIMIT 1",
            (*args, qualifier) if match else args,
        ).fetchone()
        return (row[0], row[1]) if row else None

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
        now = int(time.time())
        rows = [(source, site, m.t, m.flow, m.area, m.width, m.velocity, now) for m in ms]
        with self._db:
            self._db.executemany(
                "INSERT INTO channel_measurements VALUES (?,?,?,?,?,?,?,?) "
                "ON CONFLICT (source, site, t) DO UPDATE SET flow=excluded.flow, area=excluded.area, "
                "width=excluded.width, velocity=excluded.velocity, fetched_at=excluded.fetched_at",
                rows,
            )
        return len(rows)

    @_locked
    def channel_measurements(self, source: str, site: str) -> list[ChannelMeasurement]:
        return [
            ChannelMeasurement(*r)
            for r in self._db.execute(
                "SELECT t, flow, area, width, velocity FROM channel_measurements "
                "WHERE source=? AND site=? ORDER BY t",
                (source, site),
            )
        ]
