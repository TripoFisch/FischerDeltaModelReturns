"""Compare two preselected events without interpreting the second as a blind trial."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"cache_pulse_20261231"))
from pulse import HOUR, SITES, START, TIMES, series, stamp  # noqa: E402


def event(full, start, end, target):
    rows = {k:v for k,v in full.items() if start <= k < end}
    if len(rows) != end-start:
        raise ValueError("need a complete window")
    crest = max(rows, key=rows.get)
    base = median(rows[k] for k in range(start, start+6))
    threshold = (rows[crest] + base)/2
    crossing = next((h for h in range(start+1, crest+1) if rows[h-1] <= threshold < rows[h]), None)
    support = (median(full[h] for h in range(24))+rows[crest])/2
    return dict(peak=rows[crest], peakHour=crest, peakTime=stamp(START+crest*HOUR), rising=crossing,
                edge=crest-start<2 or end-1-crest<2, lagFromTarget=crest-target,
                highHours=sum(rows.get(h, -1)>support for h in range(target-2,target+3)))


def predict(first, high_flow):
    return first["lag"] * (high_flow/first["up"]["peak"])**(-.4)


def study(db):
    records = [series(db, site, "discharge")[0] for site in SITES]
    rows = []
    for start, end in ((0,120),(120,168)):
        up, down = [event(q, start, end, (target-START)//HOUR if not start else
                          max((h for h in q if start <= h < end), key=q.get))
                    for q, target in zip(records, TIMES)]
        rise = down["rising"]-up["rising"] if None not in (down["rising"],up["rising"]) else None
        rows.append(dict(up=up, down=down, lag=down["peakHour"]-up["peakHour"], risingLag=rise))
    first, last = rows
    estimate = predict(first, last["up"]["peak"])
    return dict(first=first, second=last, fixedHours=first["lag"], scaledHours=estimate,
                fixedError=abs(first["lag"]-last["lag"]), scaledError=abs(estimate-last["lag"]),
                edgeLimited=any(row[k]["edge"] for row in rows for k in ("up", "down")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("db", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    with closing(sqlite3.connect(args.db.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        result = study(db)
    with args.output.open("x") as f:
        json.dump(result, f, allow_nan=False, indent=2)
        f.write("\n")
