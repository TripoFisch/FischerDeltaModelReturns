"""Retrospective review using the next recorded value, with a six-hour limit."""
import argparse
from bisect import bisect_left
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path

import numpy as np
from fdmr_runner import contest
from pairs import FORECASTS,digest
from trace_review import loaded,trajectories,evaluate
from predict import START,END,DAY
from replay import H,STEP
from two_arms import OUT,DONORS


def neighbors(values,ticks,t):
    if t not in values:
        return dict(status="missing_target")
    i=bisect_left(ticks,t)
    if i==0 or i+1>=len(ticks):
        return dict(status="missing_side")
    a,b=ticks[i-1],ticks[i+1]
    if max(t-a,b-t)>6*H:
        return dict(status="gap_over_six_hours")
    return dict(status="matched",before_minutes=(t-a)/60,after_minutes=(b-t)/60,
                change_before=values[t]-values[a],change_after=values[b]-values[t])


def review(values,clock,t):
    row=neighbors(values,clock,t)
    if row["status"]!="matched":
        return row
    span=[s for s in range(t-DAY,t,STEP) if s in values and s-STEP in values]
    if len(span)<48:
        return dict(row,status="short_history")
    change=float(np.median([abs(values[s]-values[s-STEP]) for s in span]))
    scale=float(np.median([abs(values[s]) for s in range(t-DAY,t,STEP) if s in values]))
    threshold=max(.1,12*change,.2*scale)
    a,b=row["change_before"],row["change_after"]
    flag=a*b<0 and min(abs(a),abs(b))>threshold and abs(a+b)<=.1*min(abs(a),abs(b))
    return dict(row,status="review" if flag else "ordinary",threshold=threshold,exact_pairs=len(span))


def detail(db,source,site,parameter,t):
    tests=db.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
                     (source,site,parameter)).fetchall()
    if len(tests)!=1:
        return dict(status="unavailable")
    k,unit=tests[0]
    available=dict(db.execute("SELECT t,value FROM obs WHERE series_id=? AND value IS NOT NULL "
                              "AND t BETWEEN ? AND ?",(k,t-6*H,min(END,t+6*H))))
    return dict(neighbors(available,sorted(available),t),unit=unit)


def audit(db,stations,worst):
    counts=[]
    flags=[]
    for source,site in sorted(stations):
        q=loaded(db,source,site,"discharge")
        clock=sorted(q)
        status=Counter()
        for t in clock:
            if t<START or t>END:
                continue
            result=review(q,clock,t)
            status[result["status"]]+=1
            if result["status"]!="review" and (site!=OUT or t!=worst):
                continue
            nearby={"stage":detail(db,source,site,"gage_height",t)}
            if site==OUT:
                for s in DONORS:
                    nearby[s]=detail(db,"usgs",s,"discharge",t)
                for field in ("water_temperature","turbidity_fnu","specific_conductance"):
                    nearby[field]=detail(db,source,site,field,t)
                for s,p in (("VER","specific_conductance"),("VER","water_temperature"),("MSD","gage_height")):
                    nearby[s+"_"+p]=detail(db,"cdec",s,p,t)
            flags.append(dict(source=source,site=site,t=t,**result,context=nearby))
        metrics={k:status[k] for k in ("ordinary","review","missing_side","gap_over_six_hours","short_history")}
        assert sum(metrics.values())==sum(status.values())
        counts.append(dict(source=source,site=site,readings=sum(status.values()),**metrics))
    return counts,flags


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("tracks","stress","folder","store","destination"):
        p.add_argument(arg,type=Path)
    args=p.parse_args()
    assert digest(args.tracks)==FORECASTS
    stations={(r["source"],r["site"]) for line in args.tracks.read_text().splitlines()
              if (r:=json.loads(line))["region"]=="sf-bay-delta" and r["param"]=="discharge" and r["reach"]!="delta"}
    stations.add(("usgs",OUT))
    with args.stress.open() as f:
        target={int(r["worst"]) for r in csv.DictReader(f) if r["model"]=="hold" and r["panel"]=="raw"}
    assert len(target)==1
    with closing(contest._read_only(args.store.resolve())) as db:
        counts,flags=audit(db,stations,target.pop())
        discharge=loaded(db,"usgs",OUT,"discharge")
    times={r["t"] for r in flags if r["site"]==OUT and r["status"]=="review"}
    scores=[r for r in evaluate(trajectories(args.folder,discharge),times) if r["panel"]!="one_time"]
    args.destination.mkdir()
    for name,rows in (("support.csv",counts),("sensitivity.csv",scores)):
        with (args.destination/name).open("x",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    (args.destination/"changes.json").write_text(json.dumps(flags,indent=2,allow_nan=False)+"\n")
    print(len(stations),sum(r["readings"] for r in counts),sum(r["review"] for r in counts),len(times))


if __name__=="__main__":
    main()
