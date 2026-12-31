"""Lock forward Bay temperature candidates using issued data alone."""
from collections import Counter
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from tools.validation.bay_thermal_renewal_20261231 import renew

base = renew.base


def predictions(db, cycle, pub, geometry):
    c, sites = base.geometry(geometry)
    tracks, fields = base.changes(db, cycle, sites)
    names = tuple(sorted(fields))
    matrix = base.matrices(c, sites, names)
    if not matrix:
        raise ValueError("Too few independent donors")
    missing, rows = [], []
    for i, station in enumerate(names):
        src = sites[station][0]
        key = base.score.Site("bay", src, station, station, base.paired.T, "gauge")
        earlier = base.reference(*base.inherit.history(db, key, cycle), cycle)
        if earlier is None:
            missing.append(station)
            continue
        hold, mean = earlier
        weight = matrix["distance"][i]
        assert weight[i] == 0 and np.isclose(weight.sum(), 1.)
        for t in sorted(fields[station]):
            if t <= pub or t > pub+14*base.DAY or not all(t in fields[n] for n in names):
                continue
            d = np.array([fields[k][t] for k in names])
            issued = tracks[station][t]
            signals = dict(issued=issued, local=mean+d[i], distance=mean+float(weight @ d))
            proposed = float(renew.update(tracks[station], t, cycle, signals)["shared"])
            assert np.isfinite([issued, hold, proposed]).all()
            rows.append(dict(site=station, source=src, target=t, day=base.score.lead(t, pub),
                             issued=issued, hold=hold, shared=proposed))
    return rows, missing


def frozen(rows, cutoff):
    future = [r for r in rows if r["target"] > cutoff]
    pairs = {(r["site"],r["target"]) for r in future}
    if not future or len(pairs) != len(future):
        raise ValueError("No future observations or ambiguous times")
    return future


def main(capture, geometry, dest):
    receipt = json.loads((capture/"receipt.json").read_bytes())
    dbfile = capture/"store/ledger/sf-bay-delta.sqlite"
    req = receipt["request"]
    cycle, pub = req["issue"], req["published"]
    if not (cycle <= pub and 1798698000 <= pub < 1798702800):
        raise ValueError("Unexpected release")
    if dbfile.stat().st_size != receipt["bytes"]:
        raise ValueError("Unexpected snapshot size")
    with dbfile.open("rb") as stream:
        checksums = {"store/ledger/sf-bay-delta.sqlite": hashlib.file_digest(stream,"sha256").hexdigest()}
    actual = hashlib.sha256(json.dumps(checksums, separators=(",",":")).encode()).hexdigest()
    if actual != receipt["digest"]:
        raise ValueError("Archive checksum changed")
    with closing(base.score.contest._read_only(dbfile)) as db:
        pairs = db.execute("SELECT kind,published FROM publication_receipts WHERE cycle=? "
                           "AND kind IN ('live','live:ours') ORDER BY kind", (cycle,)).fetchall()
        if [tuple(r) for r in pairs] != [("live",pub),("live:ours",pub)]:
            raise ValueError("Missing paired publication")
        rows, missing = predictions(db, cycle, pub, geometry)
    locked = int(time.time())
    if locked < pub or locked > pub+base.DAY:
        raise ValueError("Outside first day")
    future = frozen(rows, locked)
    blob = json.dumps(future, sort_keys=True, allow_nan=False).encode()
    report = dict(cycle=cycle, published=pub, locked=locked, rows=len(future),
                  excluded=len(rows)-len(future), noHistory=missing,
                  sites=dict(Counter(r["site"] for r in future)),
                  first=min(r["target"] for r in future), last=max(r["target"] for r in future),
                  unit="degC", quantity="water_temperature", archive=receipt["digest"],
                  fileSha256=hashlib.sha256(blob).hexdigest())
    dest.mkdir(mode=0o700)
    for name, value in [("values.json", blob), ("seal.json", json.dumps(report, indent=2).encode())]:
        with (dest/name).open("xb") as f:
            f.write(value)
        (dest/name).chmod(0o400)
    print(json.dumps(report))


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
