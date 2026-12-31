"""Closed CDEC replay. Neither writer is allowed to modify an input file."""

import argparse
import csv
import hashlib
import json
import sqlite3
import tempfile
import time
import zlib
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from statistics import median
from unittest.mock import patch

from fdmr_adapters.cdec import CdecAdapter
from fdmr_store import Store, Value

END = 1798675200
DAY = 86400


def archived(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def sample(store):
    batch = defaultdict(list)
    with closing(archived(store / "fdmr.sqlite")) as db:
        for site, field, unit, t, x, q in db.execute(
            "SELECT site,parameter,unit,t,value,qualifier FROM series JOIN obs ON id=series_id "
            "WHERE source='cdec' AND t>=? AND t<? ORDER BY site,parameter,t",
            (END - 16 * DAY, END),
        ):
            batch[site, field, unit].append(Value(t, x, q))
    assert batch
    return batch


def send(store, batch, candidate, receipt):
    c = CdecAdapter(store)
    count = 0
    with patch("fdmr_store.time.time", return_value=receipt):
        changes = store._db.total_changes
        start = time.perf_counter()
        cpu = time.process_time()
        for (site, field, unit), rows in batch.items():
            if candidate:
                count += c._save(site, field, unit, rows)
            else:
                count += store.put_values("cdec", site, field, unit, rows)
        elapsed = time.perf_counter() - start
        processor = time.process_time() - cpu
    assert count == sum(map(len, batch.values()))
    return {
        "accepted": count,
        "changes": store._db.total_changes - changes,
        "elapsed": elapsed,
        "cpu": processor,
    }


def compare(left, right):
    current = "SELECT site,parameter,unit,t,value,qualifier FROM series JOIN obs ON id=series_id ORDER BY 1,2,4"
    assert list(left._db.execute(current)) == list(right._db.execute(current))
    for p, station in left._db.execute("SELECT parameter,site FROM series"):
        assert left.latest("cdec", station, p) == right.latest("cdec", station, p)


def measure(base, batch):
    old = {k: [v for v in vs if v.t < END - 3600] for k, vs in batch.items()}
    old = {k: v for k, v in old.items() if v}
    contacts = sum(
        len(values)
        for k, values in old.items()
        if not any(x.qualifier is not None for x in batch[k])
    )
    rows = []
    with (
        closing(Store(base / "one.sqlite")) as left,
        closing(Store(base / "two.sqlite")) as right,
    ):
        for store in (left, right):
            send(store, old, False, END)
        for step in range(6):
            for candidate in (step % 2, 1 - step % 2):
                store = right if candidate else left
                stats = send(store, batch, candidate, END + 3600 * (step + 1))
                rows.append({"run": step, "candidate": candidate, **stats})
            compare(left, right)
            for store, expected in ((left, 0), (right, contacts)):
                n = store._db.execute(
                    "SELECT count(*) FROM obs WHERE fetched_at<=?", (END,)
                ).fetchone()[0]
                assert n == expected
    medians = {}
    for label in ("cpu", "elapsed", "changes"):
        for c in (0, 1):
            medians[f"{label}_{c}"] = median(
                r[label] for r in rows if r["candidate"] == c
            )
    return rows, {
        "totalSeries": len(batch),
        "eligibleRepeats": contacts,
        "taggedSeries": sum(
            any(v.qualifier is not None for v in vs) for vs in batch.values()
        ),
        "laterOnly": sum(map(len, batch.values())) - sum(map(len, old.values())),
        **medians,
    }


def snapshots(path):
    # Reconstruct the last two saved station histories, never the verification table.
    with closing(archived(path)) as db:
        for pid, site in db.execute(
            "SELECT id,site FROM points WHERE source='cdec' AND parameter='specific_conductance' "
            "AND reach='delta' ORDER BY id"
        ):
            captures = []
            for state, recorded in db.execute(
                "SELECT state,recorded FROM baseline_snapshots JOIN cycles USING(cycle,kind) "
                "WHERE point=? AND kind='live:ours' AND recorded<? ORDER BY recorded DESC LIMIT 2",
                (pid, END),
            ):
                s = json.loads(state)
                blob = zlib.decompress(bytes.fromhex(s["history_zlib_hex"]))
                assert s["history_sha256"] == hashlib.sha256(blob).hexdigest()
                assert s["captured_at"] == recorded and s["unit"] == "uS/cm"
                values = json.loads(blob)["rows"]
                assert all(
                    t <= s["origin"] and cap <= recorded for t, x, q, cap in values
                )
                captures.append((recorded, [Value(t, x, q) for t, x, q, _ in values]))
            if len(captures) == 2:
                yield site, pid, captures[1], captures[0]


def replay(store):
    for site, pid, (at, a), (later, b) in snapshots(
        store / "ledger/sf-bay-delta.sqlite"
    ):
        assert at < later
        k = (site, "specific_conductance", "uS/cm")
        first = {r.t: r for r in a}
        overlap = sum(r == first.get(r.t) for r in b)
        revised = sum(r.t in first and r != first[r.t] for r in b)
        assert not any(r.qualifier for r in b)
        with closing(Store()) as left, closing(Store()) as right:
            for candidate, db in enumerate((left, right)):
                send(db, {k: a}, False, at)
                send(db, {k: b}, candidate, later)
            compare(left, right)
            old, new = [
                set(db.snapshot_values("cdec", *k[:2], 0, at + 1, at))
                for db in (left, right)
            ]
            assert old <= new
            assert new - old == {
                (r.t, r.value, r.qualifier, at) for r in b if r == first.get(r.t)
            }
            assert all(
                (r.t, r.value, r.qualifier, at) not in new
                for r in b
                if r.t in first and r != first[r.t]
            )
            yield {
                "site": site,
                "point": pid,
                "first": at,
                "second": later,
                "earlierCount": len(a),
                "laterCount": len(b),
                "overlap": overlap,
                "revised": revised,
                "old": len(old),
                "proposed": len(new),
            }


def save(path, rows):
    with path.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    examples = list(replay(args.store))
    assert any(v["site"] == "OBI" and v["overlap"] > 0 for v in examples)
    args.output.mkdir()
    batch = sample(args.store)
    with tempfile.TemporaryDirectory(dir=args.output) as folder:
        timing, d = measure(Path(folder), batch)
    save(args.output / "timing.csv", timing)
    save(args.output / "capture.csv", examples)
    d["preserved"] = sum(x["proposed"] - x["old"] for x in examples)
    d["revised"] = sum(x["revised"] for x in examples)
    d["capturePairs"] = len(examples)
    d["passes"] = d["cpu_1"] < d["cpu_0"] and d["elapsed_1"] < d["elapsed_0"]
    (args.output / "checks.json").write_text(json.dumps(d, indent=2) + "\n")
    print(d)


if __name__ == "__main__":
    main()
