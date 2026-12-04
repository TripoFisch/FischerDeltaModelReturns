"""Freeze ledgers and only their verification series for off-host scoring.

Read-only source connections; no migration or long scoring transaction on the
live observation store. Observations are latest stored versions at capture,
not a reconstruction of the versions held at older forecast origins.
"""

import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import time


def freeze(store_path, ledger_dir, regions, destination, now=None):
    now = int(time.time()) if now is None else now
    destination.mkdir(parents=True, exist_ok=False)
    requested = set()
    ledger_paths = []
    for region in regions:
        if not region or Path(region).name != region or region in (".", ".."):
            raise ValueError("region must be a plain directory name")
        target = destination / f"{region}.sqlite"
        with sqlite3.connect(f"{(ledger_dir / target.name).resolve().as_uri()}?mode=ro", uri=True) as src, sqlite3.connect(target) as dst:
            src.backup(dst, pages=256)
            requested.update(dst.execute("SELECT DISTINCT source,site,parameter FROM points"))
        ledger_paths.append(target)
    target = destination / "observations.sqlite"
    count = 0
    with sqlite3.connect(f"{store_path.resolve().as_uri()}?mode=ro", uri=True) as src, sqlite3.connect(target) as dst:
        dst.executescript("CREATE TABLE series(id INTEGER PRIMARY KEY,source TEXT,site TEXT,parameter TEXT,unit TEXT);"
                          "CREATE TABLE obs(series_id INTEGER,t INTEGER,value REAL,qualifier TEXT,fetched_at INTEGER,PRIMARY KEY(series_id,t)) WITHOUT ROWID;")
        for source, site, parameter in sorted(requested):
            row = src.execute("SELECT id,source,site,parameter,unit FROM series WHERE source=? AND site=? AND parameter=?",
                              (source, site, parameter)).fetchone()
            if row is None:
                continue
            dst.execute("INSERT INTO series VALUES (?,?,?,?,?)", row)
            cursor = src.execute("SELECT series_id,t,value,qualifier,fetched_at FROM obs WHERE series_id=? AND t>=? AND t<=? AND fetched_at<=?",
                                 (row[0], now - 75 * 86400, now, now))
            while rows := cursor.fetchmany(10_000):
                count += len(rows)
                if count > 5_000_000:
                    raise ValueError("observation subset exceeds the declared five-million-row budget")
                dst.executemany("INSERT INTO obs VALUES (?,?,?,?,?)", rows)
        dst.commit()
    files = {}
    for path in [*ledger_paths, target]:
        with path.open("rb") as stream:
            files[path.name] = {"sha256": hashlib.file_digest(stream, "sha256").hexdigest(), "bytes": path.stat().st_size}
    manifest = {"schema": 1, "captured_at": now, "regions": regions, "observation_rows": count,
                "history_days": 75, "files": files,
                "observations": "latest stored versions with observation and write times through capture; no older availability claim"}
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--ledgers", type=Path, required=True)
    parser.add_argument("--regions", nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(freeze(args.store, args.ledgers, args.regions, args.output)))
