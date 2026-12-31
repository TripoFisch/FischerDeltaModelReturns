"""Reproduce two earlier outlet controls and compare the registered common alternatives."""
from collections import defaultdict
from contextlib import closing
from pathlib import Path
from statistics import median
import argparse
import csv
import json

import numpy as np
from assess import windows
from assess_route import reference
from duplicate_columns import all_files
from evaluate import panels
from fdmr_runner import contest
from generate import site_id
from head_to_head import H
from pairs import digest,DAY,FORECASTS
from predict import END
from residual import VARIANTS
from two_arms import OUT


def masks(name,issue,prior,t,q,threshold,competitor,flags):
    pub=prior["publication"]
    if name=="feather":
        for block,valid in panels(prior,t,q,threshold):
            yield block,valid,None
            if block=="full":
                elapsed=(t-pub-1)//DAY+1
                yield "days2_7",valid&(elapsed>=2)&(elapsed<=7),None
                yield "days8_14",valid&(elapsed>=8),None
            if block=="day1":
                yield "first_half",valid&(t<=pub+DAY//2),None
                yield "second_half",valid&(t>pub+DAY//2),None
                published=np.asarray([competitor.get(int(s),np.nan) for s in t])
                yield "issued_day1",valid&np.isfinite(published),published
        if pub+DAY>END:
            yield "partial",(t<=END)&(t>pub)&np.isfinite(q),None
    else:
        for block,valid in windows(t,q,issue,prior):
            yield block,valid,None
            if block in ("day1","full"):
                yield "trace_"+block,valid & ~np.isin(t,flags),None
        stop=max(competitor)
        provider=np.asarray([competitor.get(int(s),np.nan) for s in t])
        for label,cut in (("issued_day1",pub+DAY),("issued_span",stop)):
            native=(t>pub)&(t<=cut)&(t<=stop)&(t%H==0)
            assert np.isfinite(provider[native]).all()
            verified=native&np.isfinite(q)
            minimum=18 if label=="issued_day1" else .75*native.sum()
            if cut<=END and verified.sum()>=minimum:
                yield label,verified,provider


def rows_for(args,db):
    assert digest(args.tracks)==FORECASTS
    issued={r["issue"]:dict(zip(r["targets"],r["forecast"]["issued"],strict=True))
            for line in args.tracks.read_text().splitlines()
            if (r:=json.loads(line))["site"]=="FSB" and r["param"]=="discharge"}
    _,provider=all_files(args.agency,args.vernalis/"receipt.json")
    assert provider
    flags=[r["t"] for r in json.loads(args.flags.read_text()) if r["site"]==OUT and r["status"]=="review"]
    verification=json.loads((args.folder/"receipt.json").read_text())
    groups=defaultdict(list)
    for name,study in verification.items():
        cohort=json.loads((getattr(args,name)/"receipt.json").read_text())
        threshold=None
        if name=="feather":
            threshold=median(r["variability"] for r in cohort.values())
        else:
            cohort=cohort["runs"]
        for serial,spec in study["runs"].items():
            if "excluded" in spec:
                continue
            issue=int(serial)
            prior=cohort[serial]
            assert spec["linked"]==prior["sha256"]
            path=args.folder/(name+"-"+serial+".npz")
            assert digest(path)==spec["sha256"]
            with np.load(path,allow_pickle=False) as packet:
                t=packet["times"]
                if name=="feather":
                    q=reference(db,"FSB",t)
                    rival=issued[issue]
                else:
                    values=dict(db.execute(
                        "SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? AND value IS NOT NULL",
                        (site_id(db),spec["publication"],min(END,int(t[-1])))))
                    q=np.array([values.get(int(s),np.nan) for s in t])
                    rival=provider[prior["zip_sha256"]]
                models={k:packet[k] for k in packet.files if k!="times"}
                for label,valid,source in masks(name,issue,prior,t,q,threshold,rival,flags):
                    if not valid.any():
                        continue
                    errors={k:x[valid]-q[valid] for k,x in models.items()}
                    if source is not None:
                        errors["comparison"]=source[valid]-q[valid]
                    groups[name,label].append((serial,t[valid],errors))
    return groups


def scores(groups):
    for (name,block),group in sorted(groups.items()):
        for launch,events in [("pooled",group),*((r[0],[r]) for r in group)]:
            t=np.concatenate([times for _,times,_ in events])
            hold=np.concatenate([x["hold"] for _,_,x in events])
            times,index=np.unique(t,return_inverse=True)
            worst=times[np.argmax(np.bincount(index,weights=hold*hold))]
            for method in events[0][2]:
                err=np.concatenate([row[method] for _,_,row in events])
                assert np.isfinite(err).all()
                sensitivity=err[t!=worst]
                yield dict(river=name,block=block,start=launch,issues=len(events),method=method,n=len(t),
                           unique=len(times),rmse=float(np.sqrt(np.mean(err**2))),mae=float(np.mean(abs(err))),
                           bias=float(np.mean(err)),without_worst=float(np.sqrt(np.mean(sensitivity**2)))
                           if len(sensitivity) else None)


def outcomes(rows):
    result={}
    for name in ("feather","vernalis"):
        index={(r["block"],r["method"]):r for r in rows if r["start"]=="pooled" and r["river"]==name}
        individual={(r["start"],r["method"]):r for r in rows
                    if r["start"]!="pooled" and r["block"]=="full" and r["river"]==name}
        records={}
        for method in VARIANTS:
            rejects=[]
            for block in ("day1","full","early","late","newest","high","low","days2_7","days8_14",
                          "issued_day1","issued_span"):
                if block=="issued_span" and name=="feather":
                    continue
                test=index.get((block,method))
                if not test:
                    rejects.append(block+" support")
                    continue
                if block in ("day1","full","issued_day1","issued_span"):
                    for control in (("comparison",) if block.startswith("issued") else ("branch","hold")):
                        base=index[block,control]
                        if any(test[k]>=base[k] for k in ("rmse","mae")):
                            rejects.append(block+" against "+control)
                elif test["rmse"]>1.05*index[block,"branch"]["rmse"]:
                    rejects.append(block+" protection")
            starts=[i for i,k in individual if k==method]
            better=sum(individual[i,method]["rmse"]<individual[i,"hold"]["rmse"] for i in starts)
            if not starts or 2*better<len(starts):
                rejects.append("full launches")
            records[method]=dict(failed=rejects,full_wins=better,full_starts=len(starts))
        result[name]=records
    return result


def reproduce(rows):
    root=Path(__file__).resolve().parent.parent
    index={(r["river"],r["block"],r["method"]):r for r in rows if r["start"]=="pooled"}
    checked=0
    for key,panel,place,file in (("feather_transit","all","feather","summary.csv"),
                                 ("feather_transit","public","feather","summary.csv"),
                                 ("vernalis_transfer","measured","vernalis","summary.csv"),
                                 ("vernalis_columns","measured","vernalis","outcomes.csv")):
        with (root/(key+"_20261231")/file).open() as f:
            for r in csv.DictReader(f):
                if r["panel"]!=panel or r["start"]!="pooled":
                    continue
                if panel=="public" and r["block"]!="day1":
                    continue
                block="issued_day1" if r["block"]=="day1" and (panel=="public" or file=="outcomes.csv") else r["block"]
                method="comparison" if r["method"] in ("issued","cnrfc") else r["method"]
                if method not in ("comparison","hold","branch","change","join","sparse"):
                    continue
                row=index[place,block,method]
                assert row["n"]==int(r["samples"]) and abs(row["rmse"]-float(r["rmse"]))<1.e-8
                checked+=1
    print("Matched earlier control groups",checked)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("folder","store","tracks","agency","feather","vernalis","flags"):
        p.add_argument(arg,type=Path)
    args=p.parse_args()
    with closing(contest._read_only(args.store.resolve())) as db:
        rows=list(scores(rows_for(args,db)))
    reproduce(rows)
    report=outcomes(rows)
    (args.folder/"checks.json").write_text(json.dumps(report,indent=2)+"\n")
    for fn,total in (("summary.csv",True),("starts.csv",False)):
        with (args.folder/fn).open("x",newline="") as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
            w.writeheader()
            w.writerows(r for r in rows if (r["start"]=="pooled")==total and
                        (total or r["block"] in ("day1","full","issued_day1","issued_span")))


if __name__=="__main__":
    main()
