"""In-memory only. Preserve original public features and independent time axes."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from dataclasses import replace
from statistics import median

from id_sources import STARTS, checksum, groups, keyed, rows, save, stable


class Archive:
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("""CREATE TABLE features(
            station TEXT NOT NULL, fid TEXT NOT NULL, event INTEGER NOT NULL,
            modified REAL NOT NULL, visit TEXT NOT NULL, number TEXT NOT NULL,
            data TEXT NOT NULL, PRIMARY KEY(station,fid)
            ) WITHOUT ROWID""")

    def close(self):
        self.db.close()

    def append(self, data):
        with self.db:
            for x in data:
                prior = self.db.execute(
                    "SELECT data FROM features WHERE station=? AND fid=?",
                    (x.site, x.id),
                ).fetchone()
                raw = stable(x.original)
                if prior is not None:
                    if prior[0] != raw:
                        raise ValueError("Conflict requires explicit revision policy")
                    continue
                self.db.execute(
                    "INSERT INTO features VALUES(?,?,?,?,?,?,?)",
                    (x.site, x.id, x.t, x.updated, x.v.visit, x.v.measurement, raw),
                )

    def records(self, before, known=None):
        return list(
            self.db.execute(
                """SELECT station,fid,event,modified,visit,number,data
            FROM features WHERE event<? AND (? is NULL OR modified<?)
            ORDER BY station,event,fid""",
                (before, known, known),
            )
        )


def ordered(data):
    return sorted(
        [
            (
                x.site,
                x.id,
                x.t,
                x.updated,
                x.v.visit,
                x.v.measurement,
                stable(x.original),
            )
            for x in data
        ],
        key=lambda b: (b[0], b[2], b[1]),
    )


def test(data):
    with closing(Archive()) as archive:
        archive.append(data)
        archive.append(data)
        expected = ordered(data)
        assert archive.records(STARTS[2025]) == expected
        pivot = data[len(data) // 2]
        try:
            archive.append(
                [replace(pivot, original=pivot.original | {"synthetic_change": True})]
            )
        except ValueError:
            pass
        else:
            raise AssertionError(
                "A conflicting feature silently replaced its predecessor"
            )
        assert archive.records(STARTS[2025]) == expected
        counts = {}
        for cut in (2017, 2021, 2023, 2024, 2025):
            before = STARTS[cut]
            got = archive.records(before)
            strict = archive.records(before, before)
            assert got == [v for v in expected if v[2] < before]
            assert strict == [v for v in expected if v[2] < before and v[3] < before]
            counts[str(cut - 1)] = {
                "event": len(got),
                "event_and_revision": len(strict),
            }
        return {
            "count": len(expected),
            "conflict_rejected": True,
            "cutoffs": counts,
            "digest": checksum(stable(expected).encode()),
        }


def record(r):
    return (r.m.flow, r.m.area, r.m.width, r.m.velocity)


def aliases(data):
    original = {r.key: record(r) for r in keyed(data)}
    repeated = {k: v for k, v in groups(data, "key").items() if len(v) > 1}
    summaries = {}
    for name in ("unique", "first_id", "median"):
        views = []
        for order in (data, data[::-1]):
            export = {}
            for k, items in groups(order, "key").items():
                if len(items) == 1:
                    export[k] = record(items[0])
                    continue
                if name == "unique":
                    continue
                if name == "first_id":
                    export[k] = record(min(items, key=lambda r: r.id))
                    continue
                cols = list(zip(*(record(r) for r in items), strict=True))
                export[k] = tuple(median(x) if None not in x else None for x in cols)
            views.append(export)
        assert views[0] == views[1]
        chosen = views[0]
        assert all(
            chosen[k] == value for k, value in original.items() if k not in repeated
        )
        new = sum(
            chosen[k] not in {record(x) for x in repeated[k]}
            for k in chosen.keys() & repeated.keys()
        )
        summaries[name] = {
            "exported": len(chosen),
            "changed": sum(v != original[k] for k, v in chosen.items()),
            "strictly_unobserved": new,
            "unchanged_unambiguous": len(original) - len(repeated),
        }
    return summaries


if __name__ == "__main__":
    d = rows()
    a = test(d)
    assert a == test(d[::-1])
    alternatives = aliases(d)
    print(a, alternatives)
    save("storage", {"feature_table": a, "alternatives": alternatives})
