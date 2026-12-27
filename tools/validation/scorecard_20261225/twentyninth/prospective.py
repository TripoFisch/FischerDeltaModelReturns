"""Check the locked Dec 27 experiment and, when available, score subsequent readings."""
import argparse
import csv
import hashlib
import json
import math
import sqlite3
import time
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
MODELS = ("dsm2", "deployed", "control", "trial")
DIGEST = "5fd4bd637b4767bf1270cae3b6bcd8d13600c0d4022d55ece095247e0bc50a1d"


def forecasts():
    path = ROOT / "forecast-20261227T0400Z.zip"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == DIGEST
    with ZipFile(path) as z:
        meta = json.loads(z.read("manifest.json"))
        payload = z.read("forecast.csv")
    assert hashlib.sha256(payload).hexdigest() == meta["sha256"]
    assert meta["live"]["obj"] == meta["trial"]["obj"]
    assert meta["live"]["water"] == meta["trial"]["water"]
    for arm in ("live", "trial"):
        a = meta[arm]
        assert a["first"] == a["hold"] and a["complete"] <= meta["freeze"]
        assert abs(a["check"]["unexplained"]) < a["check"]["mass_start"] * 1e-8
    assert meta["issue"] <= meta["inputs"] <= meta["freeze"] < meta["issue"] + 3600
    by_site = defaultdict(list)
    for r in csv.DictReader(payload.decode().splitlines()):
        h, t = int(r["lead"]), int(r["target"])
        assert t == meta["issue"] + h*3600
        assert all(0 < float(r[k]) < math.inf for k in MODELS)
        by_site[r["site"]].append(r)
    assert len(by_site) == 31
    for rows in by_site.values():
        assert [int(r["lead"]) for r in rows] == list(range(1, 121))
    return meta, by_site


def verify(db, out):
    """Each observation belongs to just one nearest full hour, ties to the earlier hour."""
    meta, series = forecasts()
    now = int(time.time())
    start = meta["issue"]
    db.execute("BEGIN")
    out.writerow(["site", "unit", "first_hour", "last_hour", "pairs", *MODELS])
    for site, rows in sorted(series.items()):
        first = rows[0]
        readings = db.execute(
            """SELECT o.t,o.value FROM obs o JOIN series s ON o.series_id=s.id
               WHERE s.source=? AND s.site=? AND s.parameter=?
               AND o.t>? AND o.t<=? AND o.fetched_at<=? AND o.value IS NOT NULL
               ORDER BY o.t""",
            (first["source"], site, first["quantity"], meta["freeze"], min(now, start+120*3600), now))
        chosen = {}
        for t, y in readings:
            h = (t-start+1799)//3600
            if not 6 <= h < 120 or not math.isfinite(y) or y <= 0:
                continue
            target = start+3600*h
            if target + 1800 > now:
                continue
            slot = (abs(t-target), t, y)
            if h not in chosen or slot < chosen[h]:
                chosen[h] = slot
        for low, high in ((6, 24), (24, 48), (48, 120), (6, 120)):
            sample = [(rows[h-1], y) for h, (_, _, y) in chosen.items() if low <= h < high]
            errors = []
            for key in MODELS:
                errors.append(math.sqrt(sum((float(r[key])-y)**2 for r, y in sample)/len(sample)) if sample else "")
            out.writerow([site, first["unit"], low, high-1, len(sample), *errors])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path, nargs="?", help="runner observation SQLite file, read-only")
    args = parser.parse_args()
    if args.store:
        import sys
        with closing(sqlite3.connect(args.store.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            verify(db, csv.writer(sys.stdout, lineterminator="\n"))
    else:
        data, saved = forecasts()
        print(len(saved), "series,", sum(map(len, saved.values())), "hourly predictions per model")
        print("Issue and freeze, UTC seconds", data["issue"], data["freeze"])
