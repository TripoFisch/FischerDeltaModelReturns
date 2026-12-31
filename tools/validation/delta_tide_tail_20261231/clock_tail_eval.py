"""Quantify any existing end holds on raw matched quarter-hour targets."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

import numpy as np

from clock_tail_math import DAY, STEP, checks, sf, trial
import clock_edge_files as coast
import clock_files as year
import tide_files as bands
from hindcast_data import archive as old_water, cases, future, panel


def inputs(base,folder,prior,store):
    for key in coast.MONTHS:
        src,_=coast.series(base,key,"MRZ")
        field,_=coast.series(base,key,"MRZ",True)
        yield "2022",key,coast.issue(key),14*DAY,src["target"],src["reference"],field["target"]
    for group,lib,path in [("2023",year,base),("2024",bands,prior)]:
        for key in lib.MONTHS:
            y,p,_=lib.series(path,key,"MRZ")
            water,_,_=lib.series(path,key,"MRZ",True)
            yield group,key,lib.cutoff(key),14*DAY,y,p,water
    (field,_,pred),_=panel(store,folder/"noaa","MRZ")
    for key,t,stop in cases():
        group="2026" if stop-t==14*DAY*STEP else "partial"
        yield group,key,t,(stop-t)//STEP,field,pred,field


def score(values,field,t,m):
    obs=future(field,"MRZ",t,t+m*STEP)
    out={}
    for span,label in [(m,"full"),(DAY,"last_day"),(8,"last_two_hours"),(1,"end")]:
        subset=obs[-span:]
        valid=np.isfinite(subset)
        if valid.mean()<.8:
            continue
        row=out[label]={}
        for method,v in values.items():
            d=(v[-span:][valid]-subset[valid])*100
            row[method]=float(np.sqrt(np.mean(d*d)))
    return out


def summaries(rows):
    out={}
    for tag in ("full","last_day","last_two_hours","end"):
        selected=[r for r in rows if tag in r["score"]]
        x=out[tag]=dict(starts=len(selected))
        for method in ("control","one","enough"):
            vals=[r["score"][tag][method] for r in selected]
            changed=[r for r in selected if r["changed"].get(method,False)]
            old=[r["score"][tag]["control"] for r in changed]
            future_values=[r["score"][tag][method] for r in changed]
            x[method]=dict(mean_cm=float(np.mean(vals)) if vals else None,
                           pooled_end_cm=float(np.sqrt(np.mean(np.square(vals)))) if tag=="end" and vals else None,
                           changed=len(changed),wins=sum(u<v for u,v in zip(future_values,old)),
                           changed_old_cm=float(np.mean(old)) if old else None,
                           changed_new_cm=float(np.mean(future_values)) if old else None)
    return out


def monitor(file):
    if not file.is_file():
        return dict(status="absent")
    t=int(datetime(2026,12,31,6,tzinfo=timezone.utc).timestamp())
    end=t+14*DAY*STEP
    with sqlite3.connect(file.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as c:
        sql=("select o.t,o.fetched_at from obs o join series s on s.id=o.series_id "
             "where source=? and site=? and parameter=? and o.value is not null order by o.t")
        rows=c.execute(sql,("noaa-tides","9415102","tide_prediction")).fetchall()
    return dict(status="separate monitoring view",rows=len(rows),end=end,
                last=max((u for u,_ in rows),default=None),
                exact_next=sum(u==end+STEP for u,_ in rows),before_cutoff=sum(u==end+STEP and f<=t
                for u,f in rows if f is not None))


def evaluate(base,folder,prior,store,snapshot):
    sf.environment()
    checks_done=checks()
    rows=[]
    _,old,_=old_water(store)
    for group,key,t,m,water,pred,target in inputs(base,folder,prior,store):
        if t not in water:
            rows.append(dict(group=group,key=key,reason="cutoff",score={}))
            continue
        data,meta=trial(water,pred,t,m)
        changed={k:bool(np.any(data["control"]!=v)) for k,v in data.items()}
        rec=dict(key=key,group=group,cutoff=t,changed=changed,**meta)
        if group in ("2026","partial"):
            rec["historical_overlap"]=t+m*STEP+STEP in old
        rec["score"]=score(data,target,t,m)
        rows.append(rec)
    groups={q:summaries([r for r in rows if r["group"]==q]) for q in ("2022","2023","2024","2026","partial")}
    total=summaries([r for r in rows if r["group"]!="partial"])
    def gate(tag):
        primary=total["end"][tag]
        annual=all(arm[tag]["mean_cm"]<=1.01*arm["control"]["mean_cm"] for g,d in groups.items()
                   if g!="partial" for key,arm in d.items() if key in ("full","last_day") and arm["starts"])
        return dict(count=primary["changed"]>=12,final=primary["pooled_end_cm"]<total["end"]["control"]["pooled_end_cm"],
                    annual=annual,existing_request=tag=="one")
    gates={tag:gate(tag) for tag in ("one","enough")}
    dest=base/"edge-tail"
    dest.mkdir()
    sf.write(dest/"tail.json",dict(checks=checks_done,groups=groups,pooled=total,monitor=monitor(snapshot),
                                  records=rows,gates=gates))
    print(gates,total["end"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","folder","prior","store","snapshot"):
        parser.add_argument(arg,type=Path)
    evaluate(**vars(parser.parse_args()))
