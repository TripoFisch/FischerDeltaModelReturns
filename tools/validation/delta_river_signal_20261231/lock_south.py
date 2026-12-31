"""Use common upstream forecasts and original station snapshots, without outcomes."""

import argparse
import hashlib
import json
import zlib
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from lock_salt import digest, dump
from salinit import history
from score_event import PIN
from south_signal import TRIALS, proposals
from vintage import vintage

PAIRS = {
    "MSD": ("san_joaquin", "11274550", "11274000"),
    "FPT": ("river", "11425500", "11390500"),
}


def snapshot(db, site, pid, issue, recorded):
    rows = []
    z = db.execute(
        "SELECT state FROM baseline_snapshots WHERE kind='live' AND cycle=? AND point=?",
        (issue, pid),
    ).fetchone()
    if z:
        s = json.loads(z[0])
        data = zlib.decompress(bytes.fromhex(s["history_zlib_hex"]))
        assert hashlib.sha256(data).hexdigest() == s["history_sha256"]
        sample = json.loads(data)
        assert s["unit"] == sample["unit"] == "m3/s"
        assert s["origin"] == issue <= recorded == s["captured_at"]
        rows = sample["rows"]
        assert len(rows) == s["history_count"] and all(
            t <= issue and a <= recorded for t, _, _, a in rows
        )
    key = {
        "source": "usgs",
        "site": site,
        "issue": issue,
        "kind": "live",
        "param": "discharge",
    }
    return vintage(db, key, rows, Counter())


def production(db, r):
    reach, *sites = PAIRS[r["site"]]
    issue = r["issue"]
    pair = {}
    for kind, rec, pub, made in db.execute(
        "SELECT kind,recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind) "
        "WHERE cycle=? AND kind IN ('live','live:ours')",
        (issue,),
    ):
        obj = ledger._made(made)
        assert issue == ledger.stamp(obj["now"]) <= rec <= pub == r["pub"]
        assert obj["release"] == r["release"]
        pair[kind] = (
            rec,
            obj["publication_token"],
            next(z for z in obj["reaches"] if z["id"] == reach),
        )
    assert pair["live"][1] and pair["live"][1:] == pair["live:ours"][1:]
    records = []
    for site in sites:
        [(pid,)] = db.execute(
            "SELECT id FROM points WHERE site=? AND source='usgs' AND reach=? "
            "AND parameter='discharge' AND field='flow' AND relation IS NULL",
            (site, reach),
        ).fetchall()
        t, x = snapshot(db, site, pid, issue, pair["live"][0])
        future = db.execute(
            "SELECT t,value FROM predictions WHERE kind='live' AND cycle=? AND point=? ORDER BY t",
            (issue, pid),
        ).fetchall()
        if not future:
            continue
        assert all(issue <= a <= issue + 14 * 86400 for a, v in future)
        records.append(
            (t, x, np.array([a for a, _ in future]), np.array([v for _, v in future]))
        )
    return records, pair["live:ours"][0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("previous", "ledger", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    assert digest(a.previous) == PIN
    rows = [json.loads(l) for l in a.previous.open()]
    audit = []
    with closing(contest._read_only(a.ledger)) as db:
        for r in rows:
            f = r["forecast"]
            if "lasting" in f:
                f.update(dict.fromkeys(TRIALS, f["envelope_steady"]))
            if r["site"] not in PAIRS or r["param"] != "specific_conductance":
                continue
            rivers, rec = production(db, r)
            record = {
                "site": r["site"],
                "issue": r["issue"],
                "block": r["block"],
                "active": False,
            }
            audit.append(record)
            if "lasting" not in f:
                continue
            [(pid,)] = db.execute(
                "SELECT id FROM points WHERE site=? AND reach='delta' AND source='cdec' "
                "AND parameter='specific_conductance' AND relation IS NULL",
                (r["site"],),
            ).fetchall()
            t, c, n = history(
                db, r["issue"], rec, (r["site"], "cdec", r["param"], pid), "uS/cm"
            )
            assert (
                len(t) == r["samples"]
                and n == r["recovered"]
                and r["issue"] - t[-1] == r["age"]
            )
            curves, report = proposals(
                r["issue"], r["pub"], np.array(r["targets"]), f, (t, c), rivers
            )
            f.update({k: v.tolist() for k, v in curves.items()})
            record.update(active=bool(report), **report)
    assert len(audit) == 70
    a.dest.mkdir(mode=0o700)
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "active": sum(r["active"] for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
