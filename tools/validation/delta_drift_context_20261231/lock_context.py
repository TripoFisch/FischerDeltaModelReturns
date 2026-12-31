"""Lock alternatives from the historical forecast ledger alone."""

import argparse
import json
from collections import Counter
from contextlib import closing
from pathlib import Path

import numpy as np
from early_context import early, lasting, recent
from fdmr_runner import contest, ledger
from lock_salt import digest, dump
from predict import UNITS
from salinit import H, history, propose
from score_drift import PIN


def archived(db, row, meta):
    start = row["issue"]
    src, site, param, field = [row[k] for k in ("source", "site", "param", "field")]
    [(pid, initial)] = db.execute(
        "SELECT p.id,z.value FROM points p JOIN predictions z ON z.point=p.id"
        " WHERE p.reach='delta' AND p.relation IS NULL AND p.source=? AND p.site=?"
        " AND p.parameter=? AND p.field=? AND z.kind='live:ours' AND z.cycle=? AND z.t=?",
        (src, site, param, field, start, start),
    ).fetchall()
    f = row["forecast"]
    assert f["issued"][0] == initial
    date, pub, release = meta[start]
    assert pub == row["pub"] and release == row["release"]
    ts, y, n = history(db, start, date, (site, src, param, pid), UNITS[param])
    assert (
        len(ts) == row["samples"]
        and n == row["recovered"]
        and start - ts[-1] == row["age"]
    )
    targets = np.array(row["targets"])
    h = (targets - start) / H
    base = np.asarray(f["issued"])
    label, curves = propose(ts, y, start, h, base)
    assert label == row["status"]
    for m, x in curves.items():
        np.testing.assert_array_equal(x, f[m])
    known = {int(t): v for t, v in zip(ts, y) if t >= start - 72 * H}
    offers = (
        (c, meta[c][1], t, x, meta[c][2])
        for c, t, x in db.execute(
            "SELECT cycle,t,value FROM predictions WHERE point=? AND kind='live:ours'"
            " AND cycle>=? AND cycle<? AND t>=? AND t<=? AND value IS NOT NULL",
            (pid, start - 120 * H, start, start - 72 * H, start),
        )
        if c in meta and c <= meta[c][0] <= meta[c][1] <= start
    )
    times, errors, releases = recent(offers, known, start)
    background = lasting(h, base, np.asarray(f["combined"]), np.asarray(f["joint"]))
    new, available, pairs = early(start, targets, base, background, times, errors)
    for key, v in new.items():
        np.testing.assert_array_equal(v[h >= 50], background[h >= 50])
        f[key] = v.tolist()
    return {
        "site": site,
        "param": param,
        "issue": start,
        "block": row["block"],
        "release": row["release"],
        "history": len(times),
        "editions": dict(Counter(releases)),
        "active": available,
        "phaseTargets": pairs,
        "olderReleases": sum(v != release for v in releases),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("previous", "ledger", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    assert digest(a.previous) == PIN
    rows = [json.loads(s) for s in a.previous.open()]
    assert len(rows) == 875
    with closing(contest._read_only(a.ledger)) as db:
        lo = min(r["issue"] for r in rows) - 120 * H
        hi = max(r["issue"] for r in rows)
        meta = {
            c: (recorded, pub, (ledger._made(raw) or {}).get("release"))
            for c, recorded, pub, raw in db.execute(
                "SELECT cycle,recorded,published,made FROM cycles JOIN publication_receipts USING(cycle,kind)"
                " WHERE kind='live:ours' AND cycle BETWEEN ? AND ?",
                (lo, hi),
            )
        }
        audit = [archived(db, r, meta) for r in rows if "hold" in r["forecast"]]
    assert len(audit) == 790
    a.dest.mkdir()
    dump(a.dest / "forecast.jsonl", rows)
    dump(a.dest / "coverage.jsonl", audit)
    (a.dest / "coverage.json").write_text(json.dumps(audit, allow_nan=False) + "\n")
    seal = {
        "forecast": digest(a.dest / "forecast.jsonl"),
        "coverage": digest(a.dest / "coverage.jsonl"),
        "archive": PIN,
        "eligible": len(audit),
        "active": sum(r["active"] for r in audit),
    }
    (a.dest / "seal.json").write_text(json.dumps(seal, indent=2) + "\n")
    print(seal)


if __name__ == "__main__":
    main()
