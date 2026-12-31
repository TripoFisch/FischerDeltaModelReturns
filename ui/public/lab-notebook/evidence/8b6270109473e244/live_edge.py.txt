"""Retrospective edge checks, with no later sample used by any decision."""
from collections import Counter
from pathlib import Path
from contextlib import closing
import hashlib
import json
import sqlite3
import sys
import tomllib

import numpy as np

from fdmr_plugins.dsm2.gates import states_by_rule
from gate_check import write
from grade_sections import rows
from schedule_origin import DAYS,CASES,read,digest,events,utc,MANIFEST

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/"cross_channel_origin_20261231"
BAND = 30.
GAP = 8*3600
RULE = dict(open_above=BAND,max_gap_h=8)
METHODS = ("existing","grace","phase")
UNKNOWN = "unknown"


def sources(base,package):
    assert digest(package/"manifest.json")==MANIFEST
    db = package/"gauges.sqlite"
    cfg = base/"region/dsm2.toml"
    rules = tomllib.loads(cfg.read_text())["live_gate"]
    rule = next(r for r in rules if r["site"]=="DLC")
    assert rule["source"]=="cdec" and rule["parameter"]=="discharge" and rule["duration"]=="H"
    assert rule["open"]==2. and rule["closed"]==0. and all(rule[k]==v for k,v in RULE.items())
    expected = read(package/"manifest.json")["files"]["gauges.sqlite"]["sha256"]
    with db.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==expected
    return db,dict(source=expected,config=digest(cfg),threshold=BAND,max_gap=GAP,
                   request=digest(SOURCE/"receipt.json"))


def window(conn,day):
    issue = CASES[day]["issue"]
    j,unit = conn.execute(
        "SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
        ("cdec","DLC","discharge")).fetchone()
    assert unit=="m3/s"
    data = conn.execute("SELECT t,value,qualifier,fetched_at FROM obs "
                        "WHERE series_id=? AND t BETWEEN ? AND ? ORDER BY t",
                        (j,issue-72*3600,issue)).fetchall()
    assert all(issue-72*3600<=t<=issue for t,_,_,_ in data)
    timely = [(t,q) for t,q,_,receipt in data if receipt<=issue and q is not None]
    # No delivery evidence means no verified operational grade.
    assert not timely
    known = [(t,q) for t,q,_,_ in data if q is not None and np.isfinite(q)]
    notes = dict(day=day,issue=utc(issue),samples=len(data),used=len(known),timely=len(timely),
                 qualifying=sum(abs(q)>=BAND for _,q in known),status="unavailable",
                 qualifiers=len(set(str(r[2]) for r in data)),
                 earliest_fetch=utc(min(r[-1] for r in data)),latest_fetch=utc(max(r[-1] for r in data)),
                 records=hashlib.sha256(json.dumps(data,separators=(",",":")).encode()).hexdigest())
    return issue,known,notes


def state(clock,fixed):
    i = 1 if fixed else 0
    entries = list(events())
    if any(abs(clock-r[i])<=3600 for r in entries):
        return "transition"
    return [r[2] for r in entries if r[i]<=clock][-1]


def deceleration(seq,step):
    if len(seq)<3:
        return False
    (a,p),(b,q),(c,x) = seq[-3:]
    return bool(b-a==c-b==step and abs(x)<BAND and p*q>0.
                and abs(p)>abs(q)>=BAND>abs(x))


def decide(series,now,step):
    assert all(t<=now for t,q in series)
    weak = [j for j,(_,q) in enumerate(series) if abs(q)<BAND]
    strong = [j for j,(_,q) in enumerate(series) if abs(q)>=BAND]
    i = strong[-1] if strong else None
    marked = states_by_rule(series,RULE)
    current = ("open" if marked[-1][1] else "closed") if marked else UNKNOWN
    low = len(series) if i is None else len(series)-1-i
    missing = bool(not series or now-series[-1][0]>step)
    age = now-series[i][0] if i is not None else None
    suffix = series[i:] if i is not None else series
    missing |= any(b[0]-a[0]!=step for a,b in zip(suffix,suffix[1:]))
    paired = len(strong)>1 and series[i][0]-series[strong[-2]][0]<=GAP
    valid = paired and age<=GAP and not missing
    grace = phase = UNKNOWN
    if valid:
        grace = "open"
        if low==0:
            phase = "open"
        elif weak:
            expected = series[-1][0]-24*3600-50*60
            candidates = [r for r in series if abs(r[0]-expected)<=1800]
            if candidates:
                previous,value = min(candidates,key=lambda r:(abs(r[0]-expected),r[0]))
                high = [series[k][0] for k in strong]
                if (abs(value)<BAND and any(0<previous-t<=GAP/2 for t in high) and
                        any(0<t-previous<=GAP/2 for t in high)):
                    phase = "open"
    elif not missing and low*step>=GAP and (age is None or age>=GAP):
        grace = phase = "closed"
    return dict(existing=current,grace=grace,phase=phase,age_min=age//60 if age is not None else None,
                low_reports=low,missing=missing,falling=deceleration(series,step),
                last=utc(series[-1][0]) if series else None,prior_pair=paired,
                last_change=utc(marked[-1][0]) if marked else None)


def synthetic():
    def test(values,step=3600):
        t = 100*86400
        series = [(t+j*step,float(v)) for j,v in enumerate(values) if v is not None]
        return decide(series,t+(len(values)-1)*step,step)
    assert test([None,None])["grace"]==UNKNOWN
    assert test([0]*10)["phase"]=="closed"
    assert test([0,80.,0])["grace"]==UNKNOWN
    assert test([100.,65.,None,0.])["missing"]
    assert test([100.,65.,None,0.])["grace"]==UNKNOWN
    reversal = test([75.,55.,0.,-70.])
    assert reversal["grace"]==reversal["phase"]=="open"
    edge = test([90.,50.,0.])
    assert edge["existing"]=="closed" and edge["grace"]=="open" and edge["falling"]
    change = [90.,55.]+[0.]*10
    assert test(change)["grace"]=="closed" and test(change[:7])["grace"]=="open"
    assert test([80.,0.,-80.]+[95.]*23+[0.])["phase"]=="open"

def aliases(series):
    cadence = min(b[0]-a[0] for a,b in zip(series,series[1:]))
    assert cadence in (900,3600) and all(t%cadence==0 for t,_ in series)
    yield "stored",series,cadence
    for minute in (0,15,30,45):
        yield f"hour_{minute:02d}",[(t,q) for t,q in series if t%3600==60*minute],3600


def evaluate(day,series,step,issue,phase,setting):
    end = decide(series,issue,step)
    position = "open" if setting else "closed"
    last = dict(day=day,selection=phase,step=step,n=len(series),issued_history=position,
                operator=state(issue,False),fixed=state(issue,True),**end)
    rows = []
    if not series:
        return last,rows
    # Full prior support, including the hourly shifted phases. Never allow a
    # later sample to determine the last inferred state at a tested clock.
    values = []
    for cutoff in range(issue-40*3600,issue,step):
        before = [r for r in series if r[0]<=cutoff]
        assert len(before)<=len(series)
        values.append((cutoff,decide(before,cutoff,step)))
    for label,fixed in (("civil",False),("standard",True)):
        totals = {k:Counter() for k in METHODS}
        for t,r in values:
            expected = state(t,fixed)
            for k in METHODS:
                stats = totals[k]
                stats["samples"] += 1
                stats[expected] += 1
                if expected!="transition":
                    if r[k]==UNKNOWN:
                        stats["unknown"] += 1
                    elif r[k]!=expected:
                        stats["false_"+r[k]] += 1
                    else:
                        stats["matched"] += 1
        for k,s in totals.items():
            row = dict(day=day,selection=phase,step=step,clock=label,rule=k)
            for tag in ("samples","open","closed","transition","unknown","matched","false_open","false_closed"):
                row[tag] = s[tag]
            rows.append(row)
    return last,rows


def verify(coverage,final,rolling):
    synthetic()
    assert all(int(r["timely"])==0 and r["status"]=="unavailable" for r in coverage)
    assert len(coverage)==len(DAYS) and len(final)==5*len(DAYS)
    for r in rolling:
        total = int(r["samples"])-int(r["transition"])
        assert total==int(r["open"])+int(r["closed"])
        assert total==sum(int(r[k]) for k in ("unknown","matched","false_open","false_closed"))
    for r in final:
        if int(r["n"])==0:
            assert all(r[k]==UNKNOWN for k in METHODS)


def collect(base,package,out):
    db,meta = sources(base,package)
    coverage,final,rolling = [],[],[]
    command = {r["day"]:float(r["position"]) for r in rows(SOURCE/"stamps.csv")}
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True,timeout=.5)) as conn:
        inputs = {d:window(conn,d) for d in DAYS}
    for day,(issue,series,receipt) in inputs.items():
        coverage.append(receipt)
        for label,part,step in aliases(series):
            last,counts = evaluate(day,part,step,issue,label,command[day])
            final.append(last)
            rolling.extend(counts)
    verify(coverage,final,rolling)
    out.mkdir(mode=0o700)
    write(out/"coverage.csv",coverage)
    write(out/"issue.csv",final)
    write(out/"earlier.csv",rolling)
    (out/"receipt.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(len(final),len(rolling))


if __name__=="__main__":
    if len(sys.argv)>1:
        collect(*(Path(x) for x in sys.argv[1:]))
    else:
        verify(*(rows(HERE/(f+".csv")) for f in ("coverage","issue","earlier")))
        print("No timely receipts. All retrospective and synthetic checks verified.")
