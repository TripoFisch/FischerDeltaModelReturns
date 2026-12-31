"""Verify only completed elapsed bands after the signed prospective cutoff."""
import argparse
import csv
from contextlib import closing
import math
from pathlib import Path
import sqlite3
import sys
import time

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import freeze as gate

HALF = 43200
STEP = 900


def validate(folder, expected, through):
    metadata = gate.read(folder/"receipt.json")
    gate.require(metadata["type"] == "prospective", "A rehearsal cannot be verified")
    path = folder/"predictions.json"
    gate.require(metadata["sha256"] == expected == gate.sha(path.read_bytes()), "Forecast changed")
    gate.require(metadata["source"] == gate.source_hashes(), "Use the registered source revision")
    stamp = metadata["locked"]
    start = metadata["published"]
    gate.require(gate.FIRST <= start < gate.LAST and start <= stamp < gate.STOP,
                 "Invalid publication or lock")
    gate.require(stamp < through <= time.time(), "Invalid verification date")
    body = gate.read(path)
    gate.require(body["issue"] == metadata["issue"] and body["published"] == start,
                 "Forecast clock changed")
    gate.require(metadata["preissue"]["sealed"] <= body["issue"] <= start, "Preissue clock mismatch")
    return body, stamp


def measurements(db, site, stamp, through):
    key, unit = db.execute("SELECT id,unit FROM series WHERE source='cdec' AND site=? AND parameter='discharge'",
                           (site,)).fetchone()
    gate.require(unit == "m3/s", "Wrong observation unit")
    return dict(db.execute(
        "SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? AND fetched_at<=? "
        "AND value IS NOT NULL AND value=value", (key, stamp, through, through)))


def bands(start, through):
    intervals = min(28, (through-start)//HALF)
    for i in range(intervals):
        yield "half_" + str(i+1), start + i*HALF, start+(i+1)*HALF
    for name, first, last in (("day1",0,2), ("days2_7",2,14), ("days8_14",14,28), ("all14",0,28)):
        if intervals >= last:
            yield name, start + first*HALF, start + last*HALF


def table(body, stamp, through, observations):
    axis = body["forecast"]["times"]
    gate.require(axis == list(range(body["issue"]+STEP,body["issue"]+28*HALF+1,STEP)), "Time grid changed")
    for site in ("GRL","FSB"):
        estimates = {k[len(site)+1:]: dict(zip(axis, v, strict=True)) for k,v in body["forecast"].items()
                     if k.startswith(site+"_")}
        gauges = observations[site]
        for panel in ("private", "published", "source"):
            models = dict(estimates)
            if panel == "published":
                models["published"] = dict(body["official"][site])
            if panel == "source":
                if site != "GRL":
                    continue
                models["provider"] = dict(body["provider"])
            common = set.intersection(*(set(s) for s in models.values()))
            for label, lo, hi in bands(body["published"], through):
                planned = [t for t in axis if lo < t <= hi]
                available = [t for t in planned if t > stamp and t in common]
                paired = [t for t in available if t in gauges and math.isfinite(gauges[t])]
                if not available:
                    continue
                if label.startswith("half_"):
                    groups = [available]
                else:
                    groups = [[t for t in available if base < t <= base + 2*HALF]
                              for base in range(lo,hi,2*HALF)]
                complete = all(day and sum(t in paired for t in day) >= .75*len(day) for day in groups)
                if panel == "source" and hi > max(common):
                    # Never characterize the shared product as a full-duration source score.
                    complete = False
                for name, values in models.items():
                    errors = np.array([values[t]-gauges[t] for t in paired])
                    yield dict(station=site, panel=panel, window=label, method=name, nominal_start=body["issue"],
                               public_start=body["published"], private_lock=stamp, planned=len(planned),
                               common_after_lock=len(available), verified=len(paired), usable=complete,
                               first_epoch=paired[0] if paired else None, last_epoch=paired[-1] if paired else None,
                               rmse=float(np.sqrt(np.mean(errors**2))) if complete else None,
                               mae=float(np.mean(abs(errors))) if complete else None,
                               bias=float(np.mean(errors)) if complete else None)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("digest")
    p.add_argument("observations", type=Path)
    p.add_argument("through", type=int)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    body, stamp = validate(args.folder, args.digest, args.through)
    gate.require(body["published"] + HALF <= args.through, "First twelve hours have not elapsed")
    with closing(sqlite3.connect(args.observations.resolve().as_uri()+"?mode=ro", uri=True, timeout=1.)) as db:
        readings = {site: measurements(db,site,stamp,args.through) for site in ("GRL","FSB")}
    rows = list(table(body, stamp, args.through, readings))
    gate.require(rows, "No mature targets")
    with args.output.open("x", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
