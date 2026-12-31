"""Read published numerical series and original persistence before reading any outcomes."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np

from fdmr_runner.baselines import persistence
from forecast import HOUR, PIERS, STARTS, check, db, digest, iso, record, save
from recovery import unpack


CASES = {
    "SCQC1": ("bay", "salinity", "salinity", "live"),
    PIERS[0]: ("bay", "salinity", "salinity", "live"),
    "ANH": ("delta", "ec", "specific_conductance", "live:ours"),
}


def prior(conn, site, start):
    reach, field, parameter, kind = CASES[site]
    selected = conn.execute(
        "SELECT b.cycle,b.point,c.recorded,r.published,b.state FROM baseline_snapshots b "
        "JOIN cycles c USING(cycle,kind) JOIN publication_receipts r USING(cycle,kind) "
        "JOIN points p ON p.id=b.point WHERE p.reach=? AND p.field=? AND p.parameter=? "
        "AND b.kind=? AND p.site=? AND p.relation IS NULL AND r.published<? "
        "AND b.cycle>=? ORDER BY r.published DESC,c.cycle DESC LIMIT 1",
        (reach, field, parameter, kind, site, start, start-12*HOUR)).fetchone()
    if selected is None:
        return None, {"status":"no prior issue"}
    cycle, point, capture, release, text = selected
    state = json.loads(text)
    check(state["captured_at"] == capture and state["origin"] == cycle
          and cycle <= capture <= release < start, "issue clock")
    units = "uS/cm" if field == "ec" else "psu"
    t, v = unpack(state, release, start, units)
    check(np.all(t <= cycle), "future persistence")
    expected = persistence(t, v, cycle)
    held = state["persistence"]
    reason = "matched"
    if held is None:
        reason = "no original holding"
    elif expected != held:
        held = None
        reason = "unverifiable holding"
    sampled = conn.execute(
        "SELECT t,value FROM predictions WHERE cycle=? AND kind=? AND point=? "
        "AND value IS NOT NULL AND t>? AND t<=? ORDER BY t",
        (cycle, kind, point, release, start+49*HOUR)).fetchall()
    info = dict(status=reason, cycle=cycle, recorded=capture, published=release, kind=kind,
                units=units, n=len(sampled), measured=int(t[-1]) if held is not None else None)
    if not sampled:
        return None, info
    times, values = map(list, zip(*sampled))
    check(np.min(np.diff(times)) > 0 and times[0] > release and np.isfinite(values).all(),
          "invalid prediction")
    return dict(start=start, site=site, t=times, v=values, hold=held), info


def construct(base, receipt):
    receipt["starts"] = {}
    with closing(db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as conn:
        for start in STARTS:
            entries = receipt["starts"][iso(start)] = {}
            for site in CASES:
                result, entries[site] = prior(conn, site, start)
                if result is not None:
                    yield result


def seal(base, dest):
    path = dest/"previous.jsonl.gz"
    receipt = {"front":digest(dest/"holdout.jsonl.gz")}
    with path.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
        for row in construct(base, receipt):
            record(stream, row)
    receipt.update(digest=digest(path), sealed=iso(time.time()))
    save(dest/"prior.json", receipt)
    print(receipt["digest"])


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
