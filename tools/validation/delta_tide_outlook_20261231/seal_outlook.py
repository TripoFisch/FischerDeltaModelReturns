"""Freeze a late, station-only forecast before the first eligible target."""

import argparse
import hashlib
import json
import os
import time
import zlib
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from predict import UNITS, read_cycle, reference
from salinit import DAY, H, history
from trust_delta import adapt

ORIGIN = 1798692300
PUB = 1798699055
NOON = 1798718400
STOP = PUB + 14 * DAY
SHA = "fdc7394d9b7c4f1e30e64af25733eaf357b9f20eb99dd4fa8683e1cf189ca727"
GROUPS = {"specific_conductance": 23, "salinity": 2}
HERE = Path(__file__).resolve().parent


def need(condition, why):
    if not condition:
        raise ValueError(why)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def blob(data):
    return (
        json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n"
    ).encode()


def edition(db):
    meta = {}
    for k, t, p, s in db.execute(
        "SELECT kind,recorded,published,made FROM cycles JOIN publication_receipts USING (cycle,kind)"
        " WHERE cycle=? AND kind in ('live:ours','live')",
        (ORIGIN,),
    ):
        obj = ledger._made(s)
        need(
            obj and ledger.stamp(obj["now"]) == ORIGIN <= t <= p == PUB,
            "wrong publication",
        )
        meta[k] = obj
    a, b = meta["live:ours"], meta["live"]
    need(a["version"] == "ours" and b["version"] == "dsm2", "wrong pair")
    need(
        a.get("publication_token") and a["publication_token"] == b["publication_token"],
        "different run",
    )
    need(reference(a) and reference(a) == reference(b), "different reference")
    need(
        db.execute(
            "SELECT count(*) FROM baseline_snapshots WHERE cycle=? AND kind='live:ours'",
            (ORIGIN,),
        ).fetchone()
        == (0,),
        "unexpected current history",
    )
    return a["release"]


def prior(db, site, source, param, field, element):
    # Check the same receipts consumed by salinit.history, including metadata
    # that the retrospective scanner did not need for the fixed cohort.
    snapshots = db.execute(
        "SELECT state,recorded,field,element,reach,cycle FROM baseline_snapshots b"
        " JOIN cycles USING(cycle,kind) JOIN points p ON b.point=p.id"
        " WHERE kind='live:ours' AND source=? AND site=? AND parameter=?"
        " AND recorded BETWEEN ? AND ? AND cycle<? ORDER BY recorded DESC LIMIT 4",
        (source, site, param, ORIGIN - 3 * DAY, ORIGIN, ORIGIN),
    ).fetchall()
    if not snapshots:
        return "no earlier archive"
    for encoded, recorded, f, e, reach, cycle in snapshots:
        if (f, e, reach) != (field, element, "delta"):
            return "changed location"
        state = json.loads(encoded)
        data = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
        need(
            hashlib.sha256(data).hexdigest() == state["history_sha256"],
            "history integrity",
        )
        sample = json.loads(data)
        if state["unit"] != sample["unit"] or sample["unit"] != UNITS[param]:
            return "changed units"
        need(
            state["origin"] == cycle <= recorded == state["captured_at"] <= ORIGIN,
            "late history",
        )
        need(len(sample["rows"]) == state["history_count"], "history count")
        need(
            all(
                t <= cycle and acquired <= recorded
                for t, _, _, acquired in sample["rows"]
            ),
            "late sample",
        )
    return None


def construct(db):
    release = edition(db)
    locations = {}
    elements = {}
    for pid, source, site, param, field, e in db.execute(
        "SELECT id,source,site,parameter,field,element FROM points WHERE reach='delta' AND relation IS NULL"
    ):
        if param in GROUPS:
            locations[pid] = ("delta", source, site, param, field)
            elements[pid] = e
    ours, other = (read_cycle(db, ORIGIN, k, locations) for k in ("live:ours", "live"))
    need(Counter(k[3] for k in ours) == GROUPS, "incomplete input")
    records = []
    support = []
    for key, values in sorted(ours.items()):
        _, source, site, param, field = key
        row = {
            "source": source,
            "site": site,
            "param": param,
            "field": field,
            "targets": 0,
        }
        support.append(row)
        peer = other.get(key, {})
        if not values.get(ORIGIN) or not peer.get(ORIGIN):
            row["status"] = "missing origin"
            continue
        pid = values[ORIGIN][0]
        e = elements[pid]
        axis = np.array(
            sorted(
                t
                for t in values
                if ORIGIN <= t <= STOP
                and values[t]
                and values[t][0] == pid
                and peer.get(t)
                and elements[peer[t][0]] == e
            )
        )
        if len(axis) < 2 or axis[0] != ORIGIN or axis[-1] <= NOON:
            row["status"] = "no common future trajectory"
            continue
        why = prior(db, site, source, param, field, e)
        if why:
            row["status"] = why
            continue
        ts, x, n = history(db, ORIGIN, ORIGIN, (site, source, param, pid), UNITS[param])
        need(n == len(ts) and (not n or max(ts) <= ORIGIN), "unexpected history")
        base = np.array([values[t][1] for t in axis])
        status, control, variants, _ = adapt(ts, x, ORIGIN, (axis - ORIGIN) / H, base)
        row.update(
            status=status, samples=n, ageSeconds=ORIGIN - int(ts[-1]) if n else None
        )
        if not variants:
            continue
        curves = {m: control[m] for m in ("hold", "damped", "tide")}
        curves.update(
            issued=base, DSM2=np.array([peer[t][1] for t in axis]), **variants
        )
        future = axis > NOON
        row["targets"] = int(future.sum())
        records.append(
            {
                "site": site,
                "source": source,
                "param": param,
                "field": field,
                "element": e,
                "targets": axis[future].tolist(),
                "forecasts": {k: v[future].tolist() for k, v in curves.items()},
            }
        )
    need(
        len({(r["site"], r["source"], r["param"]) for r in support}) == len(support),
        "duplicate record",
    )
    return records, support, release


def freeze(source, destination):
    need(PUB < int(time.time()) < NOON, "the lock window has closed")
    need(sha(source) == SHA, "not the registered issue ledger")
    with closing(contest._read_only(source)) as db:
        rows, support, release = construct(db)
    payload = blob(
        {
            "issue": ORIGIN,
            "published": PUB,
            "after": NOON,
            "through": STOP,
            "rows": rows,
        }
    )
    destination.mkdir(mode=0o700)
    private = destination / "predictions.json"
    with private.open("xb") as out:
        out.write(payload)
        out.flush()
        os.fsync(out.fileno())
    private.chmod(0o400)
    stamp = int(time.time())
    need(PUB < stamp < NOON, "late file")
    doc = {
        "issue": ORIGIN,
        "published": PUB,
        "after": NOON,
        "through": STOP,
        "locked": stamp,
        "release": release,
        "source": SHA,
        "forecast": sha(private),
        "support": support,
        "code": {
            p: sha(HERE / p) for p in ("plan.md", "seal_outlook.py", "score_outlook.py")
        },
    }
    with (destination / "lock.json").open("xb") as out:
        out.write(json.dumps(doc, indent=2, sort_keys=True).encode() + b"\n")
    print(
        doc["forecast"],
        len(rows),
        sum(r["targets"] for r in support),
        Counter(r["status"] for r in support),
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    opt = p.parse_args()
    os.umask(0o077)
    freeze(opt.source, opt.destination)
