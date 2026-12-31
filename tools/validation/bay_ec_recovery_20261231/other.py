"""Freeze receipt-filtered store and merged candidates before any scoring."""
from collections import Counter
import gzip
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

from prior import DAY, END, before, check, database, digest, encode, fit, merge, save, stamp


def cases(dest):
    path = dest/"cases.jsonl.gz"
    report = json.loads((dest/"prior.json").read_bytes())
    check(report["prediction_digest"] == digest(path), "altered prediction inputs")
    with gzip.open(path) as f:
        for raw in f:
            yield json.loads(raw)


def station(db, site):
    row = db.execute("SELECT id,unit FROM series WHERE source='cdec' AND site=? "
                     "AND parameter='specific_conductance'", (site,)).fetchone()
    if row is None:
        return None
    check(row[1] == "uS/cm", "units")
    return row[0]


def connect(data):
    return database(data/"store/fdmr.sqlite")


def current(db, name, issue):
    series = station(db, name)
    if series is None:
        return []
    return [(t, v, r) for t, v, r in db.execute(
        "SELECT t,value,fetched_at FROM obs WHERE series_id=? AND t>=? AND t<? AND value "
        "IS NOT NULL AND t<=fetched_at AND fetched_at<? ORDER BY t",
        (series, issue-7*DAY, issue, issue)) if math.isfinite(v)]


def predict(db, destination, stats):
    report = json.loads((destination/"prior.json").read_bytes())
    support = stats["counts"] = {name: Counter() for name in report["station_codes"]}
    counts = stats["inputs"] = Counter()
    for row in cases(destination):
        name, start, pub = (row[k] for k in ("station", "issue", "pub"))
        prior, axis = row["prior"], np.array(row["targets"])
        check(start <= pub < axis.min() <= axis.max() <= pub+14*DAY <= END, "publication")
        if prior:
            check(0 < row["prior_pub"] < start and prior == [list(e) for e in
                  before(prior, start, row["prior_pub"])], "prior capture")
        fresh = current(db, name, start)
        combined = merge(prior, fresh)
        own = support[name]
        own["issued"] += 1
        earlier = {t:(v, r) for t, v, r in prior}
        counts["prior"] += len(prior)
        counts["store"] += len(fresh)
        counts["merged"] += len(combined)
        for t, value, receipt in fresh:
            if t in earlier:
                counts["overlap"] += 1
                if value != earlier[t][0]:
                    counts["revised"] += 1
                    if receipt == earlier[t][1]:
                        counts["conflicting"] += 1
        choice = dict(station=name, issue=start, pub=pub)
        for source, data in (("store", fresh), ("merged", combined)):
            candidate, status = fit(data, start, axis)
            counts[source+"_"+status] += 1
            choice[source] = candidate
        inputs = {k: v for k, v in dict(nominal=row["nominal"], capture=row["capture"],
                                       store=choice["store"], merged=choice["merged"]).items() if v}
        if len(inputs) == 4:
            own["all"] += 1
        if "nominal" in inputs and "store" not in inputs:
            own["archive_recovers"] += 1
        if "nominal" not in inputs and "store" in inputs:
            own["store_recovers"] += 1
        for field, data in inputs.items():
            check(data["newest"] < start, "value too late")
            check(data["receipt"] <= (pub if field == "capture" else start-1), "receipt too late")
            own[field] += 1
            counts[field+"_fallback"] += int(data["fallback"])
            counts[field+"_withheld"] += int(data["withheld"])
            counts[field+"_truncations"] += data["truncations"]
        yield choice
    stats["available"] = sum(support.values(), Counter())
    stats["stations"] = {key:sum(1 for s in support.values() if s[key]) for key in stats["available"]}


def main(base, dest):
    db = connect(base)
    report = {}
    file = dest/"other.jsonl.gz"
    try:
        with file.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as output:
            for prediction in predict(db, dest, report):
                output.write(encode(prediction))
    finally:
        db.close()
    report.update(prediction_digest=digest(file), frozen=stamp(time.time()))
    return report


if __name__ == "__main__":
    data, destination = map(Path, sys.argv[1:3])
    result = main(data, destination)
    save(destination/"other.json", result)
    print(result["available"])
