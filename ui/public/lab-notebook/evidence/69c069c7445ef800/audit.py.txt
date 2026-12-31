"""Score already frozen candidates on strictly future, exact gauge times."""
from collections import Counter, defaultdict
from contextlib import closing
import csv
import json
import math
from pathlib import Path
import sqlite3
import sys

import numpy as np

from issued import START, END, DAY, sha

CONTROLS = ("issued", "hold", "publishedHold")
GROUPS = ("all", "early", "later", "lastWeek")


def observations(db, key):
    sql = ("SELECT t,value,qualifier,unit FROM obs o JOIN series s ON s.id=o.series_id "
           "WHERE source=? AND site=? AND parameter='discharge' AND t>? AND t<=? ORDER BY t")
    data, seen = {}, set()
    for t, q, label, unit in db.execute(sql, (*key, START, END)):
        if unit != "m3/s":
            raise ValueError("Non-flow units")
        if t in seen:
            data.pop(t, None)
            continue
        seen.add(t)
        valid = ((key[0] == "usgs" and label in ("Approved", "Provisional")) or
                 (key[0] == "cdec" and label in (None, "")))
        if valid and q is not None and np.isfinite(q) and q >= 0:
            data[t] = q
    return data


def windows(row, obs):
    publication, issue = row["pub"], row["issue"]
    target = np.array(row["targets"])
    if not (np.all(np.diff(target)>0) and publication >= issue and min(target)>publication
            and max(target) == issue+14*DAY):
        raise ValueError("Clock mismatch")
    h = target-publication
    ok = np.array([t in obs and t<=END for t in target])
    y = np.array([obs.get(t, np.nan) for t in target])
    periods = {"first": h<=DAY, "days2to3": (h>DAY)&(h<=3*DAY),
               "days4to7": (h>3*DAY)&(h<=7*DAY), "days8to14": h>7*DAY}
    if issue+14*DAY <= END and ok.mean() >= .80:
        periods["mature"] = h>0
        periods["day14"] = target > issue+13*DAY
    for name, mask in periods.items():
        sel = mask & ok
        count = int(sel.sum())
        if not count:
            yield name, None
            continue
        errors = {k: np.array(v)[sel]-y[sel] for k,v in row["forecast"].items()}
        summary = {}
        for k, a in errors.items():
            if not np.isfinite(a).all():
                raise ValueError("Incomplete candidate")
            summary[k] = (float(a@a), float(np.abs(a).sum()), float(a.sum()))
        val = (count, int(mask.sum()), summary, issue)
        yield name, val
        if name == "first" and count >= .80*mask.sum():
            yield "first80", val


def summarized(rows, model):
    def unit(r):
        return r[2][model][0]/r[0]
    n = sum(r[0] for r in rows)
    a, b, c = (sum(r[2][model][i] for r in rows) for i in range(3))
    x = dict(model=model, starts=len(rows), pairs=n, possible=sum(r[1] for r in rows),
             rmse=math.sqrt(a/n), mae=b/n, bias=c/n)
    for ctrl in CONTROLS:
        sq = sum(r[2][ctrl][0] for r in rows)
        diff = [r[2][model][0]-r[2][ctrl][0] for r in rows]
        x[ctrl+"Wins"] = sum(v<0 for v in diff)
        x[ctrl+"Ties"] = sum(v==0 for v in diff)
        x[ctrl+"LeaveOneOut"] = sum(a-sq-v < -1e-10 for v in diff) if len(diff)>1 else 0
    x["medianStart"] = float(np.median([math.sqrt(unit(r)) for r in rows]))
    return x


def records(path, db):
    groups = defaultdict(list)
    counters = defaultdict(Counter)
    cache, earliest = {}, {}
    with path.open() as f:
        rows = sorted((json.loads(line) for line in f), key=lambda r:(r["pub"],r["issue"]))
    seen = set()
    for row in rows:
        pair = row["pair"]
        issue = row["issue"]
        if (pair, issue) in seen:
            raise ValueError("Repeated launch")
        seen.add((pair,issue))
        key = row["source"], row["site"]
        if key not in cache:
            cache[key] = observations(db, key)
        earlier = earliest.setdefault((pair,issue//DAY), issue)
        panel = ["every"] + (["daily"] if earlier == issue else [])
        day = (issue-START)//DAY+1
        labels = ["all", "early" if day<=17 else "later"] + (["lastWeek"] if day>=24 else [])
        counters[pair]["issues"] += 1
        counters[pair]["days"] += int(earlier == issue)
        for horizon, record in windows(row, cache[key]):
            counters[pair][horizon+("Missing" if record is None else "Scored")] += 1
            if record is None:
                continue
            for cohort in panel:
                for date in labels:
                    groups[pair, cohort, date, horizon].append(record)
    return groups, counters


def score(path, receipt, dbfile, dest):
    frozen = json.loads(receipt.read_bytes())
    if sha(path) != frozen["estimateSHA256"]:
        raise ValueError("Frozen numerical forecasts changed")
    with closing(sqlite3.connect(dbfile.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        groups, audit = records(path, db)
    if {k:v["issues"] for k,v in audit.items()} != frozen["counts"]:
        raise ValueError("Missing cohort")
    dest.mkdir(mode=0o700)
    with (dest/"scores.csv").open("x", newline="") as f:
        writer = None
        for (k, panel, dates, horizon), rows in sorted(groups.items()):
            for model in rows[0][2]:
                result = dict(pair=k, panel=panel, dates=dates, horizon=horizon,
                              **summarized(rows, model))
                if not writer:
                    writer = csv.DictWriter(f, list(result), lineterminator="\n")
                    writer.writeheader()
                writer.writerow({a: round(b, 7) if isinstance(b,float) else b for a,b in result.items()})
    evidence = dict(audit=audit, observationsSHA256=sha(dbfile), estimates=frozen["estimateSHA256"],
                    clocks="Exact UTC. Lead is measured after publication. Maturity uses the nominal 336-hour end.")
    with (dest/"verification.json").open("x") as f:
        json.dump(evidence,f,indent=2)
        f.write("\n")


if __name__ == "__main__":
    score(*(Path(p) for p in sys.argv[1:]))
