"""Fix two independent river responses while their target times are in the future."""

import argparse
import hashlib
import json
import os
import time
import zlib
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import lock_flood
import lock_lasting
import numpy as np
import turnover
from fdmr_runner import contest
from lock_south import PAIRS, production
from salinit import history
from seal_outlook import (
    NOON,
    ORIGIN,
    PUB,
    SHA,
    STOP,
    UNITS,
    H,
    blob,
    edition,
    need,
    prior,
    sha,
)
from south_signal import TRIALS, proposals

HERE = Path(__file__).resolve().parent
PREVIOUS = lock_flood.PREVIOUS
FLOOD = "04f66d9f9a7f2ccee23196951a736381eaf17b99f006b2580ac763a5f7754767"
EXTRA = (*TRIALS, *turnover.TRIALS)
STATIONS = {"MSD": 6, "FPT": 414}


def verify_discharge(db, site):
    reach, *sources = PAIRS[site]
    for station in sources:
        [(element,)] = db.execute(
            "SELECT element FROM points WHERE site=? AND parameter='discharge' AND source='usgs' "
            "AND reach=? AND relation IS NULL AND field='flow'",
            (station, reach),
        ).fetchall()
        snapshots = db.execute(
            "SELECT state,recorded,field,element,reach,cycle FROM baseline_snapshots b "
            "JOIN cycles USING(cycle,kind) JOIN points p ON b.point=p.id WHERE kind='live' AND source='usgs' AND site=? "
            "AND parameter='discharge' AND recorded BETWEEN ? AND ? AND cycle<? ORDER BY recorded DESC LIMIT 4",
            (station, ORIGIN - 72 * H, ORIGIN, ORIGIN),
        ).fetchall()
        need(bool(snapshots), "missing historical release")
        for encoded, recorded, field, e, r, cycle in snapshots:
            need((field, e, r) == ("flow", element, reach), "changed upstream gauge")
            state = json.loads(encoded)
            raw = zlib.decompress(bytes.fromhex(state["history_zlib_hex"]))
            need(
                hashlib.sha256(raw).hexdigest() == state["history_sha256"],
                "receipt changed",
            )
            sample = json.loads(raw)
            need(state["unit"] == sample["unit"] == "m3/s", "wrong units")
            need(
                state["origin"] == cycle <= recorded == state["captured_at"] <= ORIGIN,
                "late archive",
            )
            need(
                len(sample["rows"]) == state["history_count"]
                and all(t <= cycle and a <= recorded for t, _, _, a in sample["rows"]),
                "bad support",
            )


def construct(db, geom, original, supplement, flood):
    old, _, guard, _ = lock_flood.construct(db, geom, original, supplement)
    need(
        not guard
        and blob(
            {
                "issue": ORIGIN,
                "published": PUB,
                "after": NOON,
                "through": STOP,
                "rows": old,
            }
        )
        == flood.read_bytes(),
        "changed flood lock",
    )
    need(
        db.execute(
            "SELECT count(*) FROM baseline_snapshots WHERE cycle=? AND kind='live'",
            (ORIGIN,),
        ).fetchone()
        == (0,),
        "new history",
    )
    with patch.object(lock_flood, "STATIONS", STATIONS):
        series = lock_flood.background(db, geom, original, supplement)
    report = []
    rows = []
    release = edition(db)
    for site, (row, clock, base) in series.items():
        verify_discharge(db, site)
        rivers, _ = production(
            db, {"site": site, "issue": ORIGIN, "pub": PUB, "release": release}
        )
        need(
            len(rivers) == 2
            and all(len(a) and a[-1] <= ORIGIN for a, _, _, _ in rivers),
            "missing river",
        )
        param = "specific_conductance"
        [(pid,)] = db.execute(
            "SELECT id FROM points WHERE site=? AND reach='delta' AND source='cdec' "
            "AND parameter=? AND field='ec' AND element=? AND relation IS NULL",
            (site, param, row["element"]),
        ).fetchall()
        need(
            prior(db, site, "cdec", param, "ec", row["element"]) is None,
            "bad local archive",
        )
        ts, c, n = history(db, ORIGIN, ORIGIN, (site, "cdec", param, pid), UNITS[param])
        need(0 < n == len(ts) and ts[-1] <= ORIGIN, "early history missing")
        f = row["forecasts"]
        need(len(set(f["hold"])) == 1 and clock[0] == ORIGIN, "changed control")
        fields = {
            "lasting": base,
            "hold": np.full_like(base, f["hold"][0]),
            "envelope_steady": base,
        }
        curves, audit = proposals(ORIGIN, PUB, clock, fields, (ts, c), rivers)
        curves.update(turnover.changes({**fields, **curves}, clock, PUB, ts, c, audit))
        early = clock <= PUB + 24 * H
        for name in EXTRA:
            need(np.array_equal(curves[name][early], base[early]), "changed first day")
            f[name] = curves[name][clock > NOON].tolist()
        report.append(
            {
                "site": site,
                "targets": len(row["targets"]),
                "audit": audit,
                "changes": {
                    k: int(
                        np.count_nonzero(np.abs(np.array(f[k]) - f["lasting"]) > 1.0e-8)
                    )
                    for k in EXTRA
                },
            }
        )
        rows.append(row)
    return rows, report


def prepare(ledger, geometry, original, supplement, flood, dest):
    need(PUB < int(time.time()) < NOON, "outside registration window")
    need(sha(ledger) == SHA and sha(geometry) == lock_lasting.GEOMETRY, "wrong inputs")
    need(
        sha(original) == lock_lasting.PRIOR
        and sha(flood) == FLOOD
        and sha(supplement) == PREVIOUS,
        "wrong earlier forecast",
    )
    rec = json.loads((lock_lasting.HERE / "supplement.json").read_bytes())
    need(rec["forecast"] == PREVIOUS and PUB < rec["locked"] < NOON, "prior seal")
    need(sha(flood) == FLOOD, "invalid flood supplement")
    parent = json.loads((lock_flood.HERE / "flood.json").read_bytes())
    need(
        parent["forecast"] == FLOOD
        and not parent["within"]
        and rec["locked"] < parent["locked"] < NOON,
        "wrong previous choice",
    )
    with closing(contest._read_only(ledger)) as db:
        rows, sites = construct(
            db, json.loads(geometry.read_bytes()), original, supplement, flood
        )
    need(
        sha(ledger) == SHA
        and sha(supplement) == PREVIOUS
        and sha(original) == lock_lasting.PRIOR,
        "archive changed",
    )
    dest.mkdir(mode=0o700)
    p = dest / "predictions.json"
    with p.open("xb") as f:
        f.write(
            blob(
                {
                    "issue": ORIGIN,
                    "published": PUB,
                    "after": NOON,
                    "through": STOP,
                    "rows": rows,
                }
            )
        )
        f.flush()
        os.fsync(f.fileno())
    p.chmod(0o400)
    now = int(time.time())
    need(parent["locked"] < now < NOON, "late lock")
    seal = {
        "forecast": sha(p),
        "previous": PREVIOUS,
        "ledger": SHA,
        "geometry": lock_lasting.GEOMETRY,
        "locked": now,
        "issue": ORIGIN,
        "published": PUB,
        "after": NOON,
        "through": STOP,
        "flood": FLOOD,
        "stations": sites,
        "sources": {
            k: sha(HERE / k)
            for k in ("lock_transfer.py", "score_transfer.py", "plan.md")
        },
    }
    with (dest / "transfer.json").open("xb") as stream:
        stream.write(blob(seal))
    print(now, sites, seal["forecast"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("ledger", "geometry", "original", "supplement", "flood", "dest"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    prepare(a.ledger, a.geometry, a.original, a.supplement, a.flood, a.dest)
