"""Score only already frozen trajectories and retain the influence of each launch."""
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from math import sqrt
import argparse
import csv
import json

import numpy as np
from evaluate import summary
from fdmr_runner import contest
from generate import site_id
from pairs import digest
from predict import DAY,START,END


def windows(t,observed,issue,spec):
    pub=spec["publication"]
    day=(issue-START)//DAY+1
    usable=t>pub
    lag=(t-pub-1)//DAY+1
    verified=usable & (t<=END) & np.isfinite(observed)
    full=t[-1]<=END and all(
        (verified & (lag==k)).sum()>=.75*(usable & (lag==k)).sum()>0 for k in range(1,15))
    if full:
        yield "full",verified
        yield "days2_7",verified & (lag>=2) & (lag<=7)
        yield "days8_14",verified & (lag>=8)
    elif t[-1]<=END and verified.any():
        yield "sparse_full",verified
    first=verified & (lag==1)
    if pub+DAY>END:
        if first.any():
            yield "partial",first
        return
    if first.sum()<72:
        if first.any():
            yield "sparse_day1",first
        return
    yield "day1",first
    half=t<=pub+DAY//2
    yield "first_half",first & half
    yield "second_half",first & ~half
    if 5<=day<=13:
        yield "early",first
    if 17<=day<=27:
        yield "late",first
    if 28<=day<=30:
        yield "newest",first
    lo,hi=spec["limits"]
    yield "low",first & (observed<=lo)
    yield "high",first & (observed>=hi)


def score(folder,db):
    groups=defaultdict(list)
    records=json.loads((folder/"receipt.json").read_text())["runs"]
    site=site_id(db)
    for sid,spec in records.items():
        if "excluded" in spec:
            continue
        issue=int(sid)
        path=folder/(sid+".npz")
        assert digest(path)==spec["sha256"]
        with np.load(path,allow_pickle=False) as packet:
            t=packet["times"]
            assert t[0]==issue+900 and np.all(np.diff(t)==900) and len(t)==1344
            observations=dict(db.execute(
                "SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? AND value IS NOT NULL",
                (site,spec["publication"],min(END,int(t[-1])))))
            obs=np.asarray([observations.get(int(s),np.nan) for s in t])
            for block,use in windows(t,obs,issue,spec):
                if not use.any():
                    continue
                for panel in ("confluence","measured"):
                    paths={k[len(panel)+1:]:packet[k] for k in packet.files if k.startswith(panel+"_")}
                    paths["hold"]=packet["hold"]
                    errors={k:x[use]-obs[use] for k,x in paths.items()}
                    groups[block,panel].append((issue,t[use],errors))
    return list(summary(groups))


def leverage(rows,feather):
    selected=[r for r in rows if r["block"]=="day1" and r["start"]!="pooled"]
    with feather.open() as f:
        for r in csv.DictReader(f):
            if r["block"]=="day1" and r["panel"]=="all":
                selected.append(dict(r,panel="feather"))
    for panel in ("confluence","measured","feather"):
        index={(r["start"],r["method"]):r for r in selected if r["panel"]==panel}
        launches=sorted({i for i,k in index})
        for omit in [None,*launches]:
            retained=[i for i in launches if i!=omit]
            if not retained:
                continue
            count=sum(int(index[i,"hold"]["samples"]) for i in retained)
            metrics={}
            for method in ("branch","hold"):
                se=sum(float(index[i,method]["rmse"])**2*int(index[i,method]["samples"]) for i in retained)
                metrics[method]=sqrt(se/count)
            wins=sum(float(index[i,"branch"]["rmse"])<float(index[i,"hold"]["rmse"]) for i in retained)
            losses=sum(float(index[i,"branch"]["rmse"])>float(index[i,"hold"]["rmse"]) for i in retained)
            yield dict(panel=panel,omitted=omit or "none",n=len(retained),pairs=count,better=wins,worse=losses,
                       equal=len(retained)-wins-losses,**metrics,
                       mse_delta=metrics["branch"]**2-metrics["hold"]**2)


def checks(rows,stress):
    index={(r["panel"],r["block"],r["method"]):r for r in rows if r["start"]=="pooled"}
    failures={}
    for panel in ("confluence","measured"):
        reject=[]
        for block in ("day1","full","days2_7","days8_14","early","late","newest","high","low"):
            test=index.get((panel,block,"branch"))
            if not test:
                reject.append(block+" missing")
                continue
            if block=="day1":
                for method in ("hold","change"):
                    ref=index[panel,block,method]
                    if test["rmse"]>.99*ref["rmse"] or test["mae"]>=ref["mae"]:
                        reject.append(block+" versus "+method)
            elif test["rmse"]>1.05*index[panel,block,"change"]["rmse"]:
                reject.append(block+" protection")
            if block=="full" and any(test["rmse"]>=index[panel,block,k]["rmse"] for k in ("join","hold")):
                reject.append("full gain")
        st=[r for r in stress if r["panel"]==panel]
        if not st or 2*st[0]["better"]<st[0]["n"]:
            reject.append("launches")
        if len(st)<2 or any(r["mse_delta"]>=0 for r in st[1:]):
            reject.append("single-launch leverage")
        failures[panel]=reject
    return failures


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("folder","store","feather"):
        p.add_argument(arg,type=Path)
    args=p.parse_args()
    with closing(contest._read_only(args.store.resolve())) as db:
        rows=score(args.folder,db)
    stress=list(leverage(rows,args.feather))
    report=checks(rows,stress)
    print(report)
    (args.folder/"failures.json").write_text(json.dumps(report,indent=2)+"\n")
    files={"summary.csv":[r for r in rows if r["start"]=="pooled"],
           "starts.csv":[r for r in rows if r["start"]!="pooled" and r["block"] in ("day1","full","partial")],
           "leverage.csv":stress}
    for key,table in files.items():
        if table:
            with (args.folder/key).open("x",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=table[0].keys(),lineterminator="\n")
                writer.writeheader()
                writer.writerows(table)


if __name__=="__main__":
    main()
