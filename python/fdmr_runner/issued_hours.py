"""Extra station predictions for one issue. The issued ledger remains authoritative.

Use after writing the ordinary predictions. Never approve a payload if any
overlap differs, and never read a private supplement as proof of publication.
"""
import base64
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import zlib

import numpy as np
from fdmr_runner import ledger

HOUR = 3600
HOURS = 336
LIMIT = 2 * 1024**2
INFLATED = 16 * 1024**2
KINDS = ("live", "live:ours")
SPARSE = frozenset(range(48)) | frozenset(range(48, HOURS+1, 6))


def require(condition, why):
    if not condition:
        raise ValueError(why)


def finite(value):
    return float(value) if np.isfinite(value) else None


def encode(data):
    return json.dumps(data, separators=(",", ":"), allow_nan=False, sort_keys=True).encode()


def verify(raw, digest, issue, token, proven):
    """Require both variants to have a receipt with this exact issue and token."""
    require(token and len(raw) <= LIMIT and hashlib.sha256(raw).hexdigest() == digest, "bad digest")
    z = zlib.decompressobj()
    plain = z.decompress(raw, INFLATED + 1)
    require(z.eof and len(plain) <= INFLATED and not z.unused_data, "bad length")
    data = json.loads(plain)
    require(data["issue"] == issue and data["token"] == token, "wrong issue")
    require(data["step"] == HOUR and data["format"] == 1, "wrong format")
    require(set(data["rows"]) == set(KINDS), "missing variant")
    for kind, points in data["rows"].items():
        require(proven(issue, kind, token), "missing publication")
        seen = set()
        for point, values in points:
            require(type(point) is int and point > 0 and point not in seen, "duplicate point")
            seen.add(point)
            prior = 0
            for hour, value, source in values:
                require(type(hour) is int and prior < hour <= HOURS and hour not in SPARSE, "duplicate hour")
                require(np.isfinite(value) and (source is None or np.isfinite(source)), "bad value")
                prior = hour
    return data


def build(folder: Path, db, issue, token):
    """Read only the same columns and physical clock as the station ledger."""
    started = time.process_time()
    ts = issue + HOUR * np.arange(HOURS + 1, dtype=np.int64)
    ordinary = {s // HOUR for s in ledger.LEADS_S if s <= HOURS * HOUR}
    require(ordinary == SPARSE and all(s % HOUR == 0 for s in ledger.LEADS_S), "unknown archive clock")
    data = dict(format=1, issue=issue, token=token, step=HOUR, rows={})
    counts = {}
    for kind in KINDS:
        stats = Counter()
        directory = folder if kind == "live" else folder / "versions/ours"
        index = json.loads((directory / "index.json").read_bytes())
        require(index["publication_token"] == token and ledger.stamp(index["now"]) == issue,
                "version or issue changed")
        reaches = {r["id"]: r for r in index["reaches"]}
        row = db.execute("SELECT made FROM cycles WHERE cycle=? AND kind=?", (issue, kind)).fetchone()
        require(row and (ledger._made(row[0]) or {}).get("publication_token") == token,
                "stale ledger")
        groups = defaultdict(dict)
        expected = {}
        for pid, reach, field, column, when, value, source in db.execute(
                "SELECT p.id,p.reach,p.field,p.element,t,value,predictions.source "
                "FROM predictions JOIN points p ON p.id=point "
                "WHERE cycle=? AND kind=? AND t BETWEEN ? AND ? ORDER BY p.id,t",
                (issue, kind, issue, issue + HOURS * HOUR)):
            require((pid, when) not in expected and (when - issue) in ledger.LEADS_S, "bad target")
            expected[pid, when] = value, source
            groups[reach, field][pid] = column
        require(groups, "empty issue")
        rows = []
        for (reach, field), columns in groups.items():
            entry = reaches[reach]

            def read(key):
                series = ledger.series(directory, entry, entry.get("time", index["time"]),
                                       key, list(columns.values()), issue)
                if series is not None:
                    return ledger.at_times(*series, ts)
                return np.full((len(ts), len(columns)), np.nan)

            model = read(field)
            key = (entry.get("source_fields") or {}).get(field)
            reference = read(key) if key else np.full_like(model, np.nan)
            for j, point in enumerate(columns):
                values = []
                for h, when in enumerate(ts):
                    v = finite(model[h, j])
                    src = finite(reference[h, j])
                    if v is None:
                        stats["missing"] += 1
                        continue
                    if h in ordinary:
                        require(expected.pop((point, int(when)), None) == (v, src), "different common value")
                        stats["matched"] += 1
                    else:
                        values.append([h, v, src])
                        stats["extra"] += 1
                        stats["extra_source"] += int(src is not None)
                rows.append([point, values])
        require(not expected, "unmatched existing values")
        stats["points"] = len(rows)
        counts[kind] = dict(stats)
        data["rows"][kind] = rows
    encoded = encode(data)
    raw = zlib.compress(encoded, level=3)
    digest = hashlib.sha256(raw).hexdigest()
    # An in-memory integrity test alone is not a public receipt.
    restored = verify(raw, digest, issue, token, lambda *_: True)
    require(restored == data, "round trip")
    return raw, dict(sha256=digest, counts=counts, bytes=len(raw), original_bytes=len(encoded),
                     cpu_s=round(time.process_time()-started, 4))


def packet(folder, db, index):
    """Carry only numeric values in the private publisher response."""
    issue = ledger.stamp(index["now"])
    raw, report = build(folder, db, issue, index["publication_token"])
    return {"payload": base64.b64encode(raw).decode("ascii"), "sha256": report["sha256"]}


def confirmed(packet, db, index):
    """Read only against the original ledger, including both publication receipts."""
    issue, token = ledger.stamp(index["now"]), index["publication_token"]
    raw = base64.b64decode(packet["payload"], validate=True)
    receipts = {}

    def proof(cycle, kind, key):
        row = db.execute(
            "SELECT made, published FROM cycles JOIN publication_receipts USING(cycle,kind) "
            "WHERE cycle=? AND kind=?", (cycle, kind)).fetchone()
        if not row or (ledger._made(row[0]) or {}).get("publication_token") != key:
            return False
        receipts[kind] = row[1]
        return True

    data = verify(raw, packet["sha256"], issue, token, proof)
    require(len(set(receipts.values())) == 1, "inconsistent issue time")
    for kind, rows in data["rows"].items():
        points = {r[0] for r in db.execute(
            "SELECT DISTINCT point FROM predictions WHERE cycle=? AND kind=? AND t BETWEEN ? AND ?",
            (issue, kind, issue, issue + HOURS * HOUR))}
        require(points and points == {row[0] for row in rows}, "inconsistent station mapping")
    return data, receipts["live"]


def retain(root, db, index, packet):
    """Install a complete supplement outside the map. A published issue is immutable."""
    data, published = confirmed(packet, db, index)
    issue = data["issue"]
    root.mkdir(parents=True, mode=0o700, exist_ok=True)
    target = root / f"{issue}.json"
    record = encode(dict(packet, issue=issue, published=published))
    fd, name = tempfile.mkstemp(dir=root)
    temp = Path(name)
    try:
        # Close the file before linking or deleting it, also on Windows.
        with os.fdopen(fd, "wb") as out:
            out.write(record)
            out.flush()
            os.fsync(out.fileno())
        try:
            os.link(temp, target)
        except FileExistsError:
            require(target.read_bytes() == record, "archive collision")
    finally:
        temp.unlink(missing_ok=True)
    return target
