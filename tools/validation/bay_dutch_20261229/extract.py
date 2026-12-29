"""Copy only the four existing public RWS series from a read-only archive."""

import hashlib
import json
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

SITES = [
    "oosterschelde.roompotsluis.buiten",
    "oosterschelde.roompotsluis.binnen",
    "stavenisse",
    "marollegat",
]
QUERY = """SELECT o.t,o.value,o.qualifier,s.unit FROM series s JOIN obs o ON o.series_id=s.id
WHERE s.source='rws' AND s.site=? AND s.parameter='water_level' AND o.t>=? AND o.t<? ORDER BY o.t"""


def stamp(date):
    return int(datetime.fromisoformat(date).replace(tzinfo=UTC).timestamp())


def sha(src):
    return hashlib.sha256(src.read_bytes()).hexdigest()


def extract(source, out):
    assert source.is_dir()
    dst = out / "ordinary.json"
    log = out / "sources.json"
    assert not dst.exists() and not log.exists()
    out.mkdir(exist_ok=True, parents=True)
    archive = source / "obs.sqlite"
    assert archive.exists()
    assert not archive.with_name("obs.sqlite-wal").exists()
    start = stamp("2026-11-21")
    end = stamp("2026-12-08T01:00")
    data = {}
    hashes = {}
    with sqlite3.connect(
        archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True
    ) as db:
        for site in SITES:
            data[site] = db.execute(QUERY, (site, start, end)).fetchall()
            incoming = source / "more" / ("pia_" + site + "_meting.json")
            hashes[incoming.name] = sha(incoming)
    dst.write_bytes(json.dumps(data, allow_nan=False, separators=(",", ":")).encode())
    hashes[dst.name] = sha(dst)
    log.write_bytes(
        (
            json.dumps(
                {"ordinary_start": start, "ordinary_stop": end, "sha256": hashes},
                indent=2,
            )
            + "\n"
        ).encode()
    )
    print("Extracted four public station streams to", dst.name)


if __name__ == "__main__":
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
