"""Verify native-clock predictions on actual coincident gauge readings."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from clock_edge_files import HERE, MONTHS, SITES, STEP, issue, save, series, sf
from clock_edge_math import METHODS
from clock_score import METHODS as COLUMNS, compare, hours
from hindcast_data import future
from tide_transfer import HORIZON
from tidefit import fit


def observed(site,t,raw):
    stop=t+HORIZON*STEP
    a=np.full(HORIZON,np.nan)
    b=a.copy()
    stride=1 if site=="MRZ" else 2
    a[stride-1::stride]=future(raw["target"],site,t,stop)
    b[1::2]=future(raw["reference"],"ref",t,stop)
    ok=np.isfinite(a)&np.isfinite(b)
    stats=dict(n=int(ok.sum()),hours=hours(ok))
    if stats["hours"] < .8*336:
        return dict(stats,status="missing")
    trial=fit(np.flatnonzero(ok),dict(reference=b,target=a),.03048)
    if trial["status"]!="ok":
        return dict(stats,status=trial["status"])
    return dict(stats,status="ok",later_at_target_min=trial["estimates"]["target"]["error_min"])


def cases(base,lock):
    rows,clocks,receipts=[],{},{}
    for key in MONTHS:
        for site,(point,source) in SITES.items():
            t=issue(key)
            stem=key+"-"+point
            raw,receipts[stem]=series(base,key,site,True,lock["sealed"])
            clocks[stem]=observed(site,t,raw)
            for predictor in ([source,point] if point!="MRZ" else [source]):
                token=stem+"-"+predictor
                trial=lock["records"][token]
                if "sha256" not in trial:
                    continue
                path=base/"coastal/sealed"/(token+".npz")
                sf.require(sf.digest(path)==trial["sha256"],"forecast digest")
                with np.load(path,allow_pickle=False) as f:
                    values=dict(f)
                for name in METHODS[1:]:
                    same=np.array_equal(values["tide"],values[name])
                    sf.require(same!=trial["parameters"][name]["changed"],"identity")
                    if point==predictor or trial["parameters"]["tide"]["lag_min"]!=0:
                        sf.require(same,"nonzero or same reference modified")
                # Reuse the validated measurement function positionally.
                # The labels of the four archived methods differ in this experiment.
                mapped={col:values[k] for col,k in zip(COLUMNS,METHODS,strict=True)}
                scores=compare(site,t,raw["target"],mapped)
                if not scores:
                    continue
                for col,name in zip(COLUMNS,METHODS,strict=True):
                    spec=trial["parameters"][name]
                    rows.append(dict(token=token,site=site,mode=trial["mode"],method=name,
                               zero=trial["parameters"]["tide"]["lag_min"]==0.,
                               changed=spec["changed"],lag=spec["lag_min"],**scores[col]))
    return rows,clocks,receipts


def summarize(rows):
    report={}
    for name in METHODS:
        this=[r for r in rows if r["method"]==name]
        base=[r for r in rows if r["method"]=="tide"]
        sf.require([r["token"] for r in this]==[r["token"] for r in base],"mask")
        stats=report[name]=dict(starts=len(this),n=sum(r["n"] for r in this),
               eligible=sum(r["zero"] for r in this),changed=sum(r["changed"] for r in this),
               wins=sum(a["full"]<b["full"] and a["centred"]<b["centred"]
                        for a,b in zip(this,base) if a["changed"]),
               harm=sum(a["full"]>1.05*b["full"] for a,b in zip(this,base)))
        for key in ("full","centred","day","timing","amplitude"):
            v=[r[key] for r in this if r[key] is not None]
            stats[key]=float(np.mean(np.abs(v))) if v else None
            if key in ("day","timing"):
                stats["n_"+key]=len(v)
    return report


def criteria(summary,name):
    def pass_station(a):
        m=a[name]
        c=a["tide"]
        return (min(m["starts"],m["n_day"],m["n_timing"])>=9 and m["changed"]>=4 and
                2*m["wins"]>m["changed"] and m["full"]<c["full"] and
                m["centred"]<c["centred"] and m["day"]<=1.05*c["day"] and m["timing"]<c["timing"])
    checks={site:pass_station(info) for site,info in summary.items()}
    safe=all(r[name]["full"]<=1.01*r["tide"]["full"] for r in summary.values() if r[name]["starts"]>=9)
    transfer=any(checks[s] for s in SITES if s!="MRZ")
    return dict(sites=checks,transfer=transfer,no_large_loss=safe,passes=checks["MRZ"] and transfer and safe)


def assess(base):
    root=base/"coastal"
    file=root/"sealed/edge-lock.json"
    sf.require(sf.digest(file)==(file.parent/"lock.sha256").read_text().strip(),"seal")
    lock=sf.read(file)
    for rel,sha in lock["code"].items():
        sf.require(sf.digest(HERE/rel)==sha,"code changed")
    rows,clocks,receipts=cases(base,lock)
    scores={s:summarize([r for r in rows if r["site"]==s and r["mode"]=="reference"]) for s in SITES}
    local={s:summarize([r for r in rows if r["site"]==s and r["mode"]=="local"]) for s in SITES if s!="MRZ"}
    thresholds={name:criteria(scores,name) for name in METHODS[1:]}
    dest=root/"edge.csv"
    with dest.open("x",newline="") as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    save(root/"edge-screen.json",dict(issued=sf.digest(file),paired=sf.digest(dest),observations=receipts,
         cases=scores,onsite=local,clocks=clocks,gates=thresholds))
    print(thresholds)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    assess(**vars(p.parse_args()))
