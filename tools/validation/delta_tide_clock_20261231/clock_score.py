"""Paired tide errors plus a separate gauge-clock measurement diagnostic."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from clock_files import GAUGES, HERE, MONTHS, STEP, SUPPLEMENT, cutoff, save, series, sf
from clock_math import METHODS, same_reference
from hindcast_data import future
from tide_transfer import DAY, HORIZON
from tidefit import fit


def rms(x):
    return float(np.sqrt(np.mean(x**2)))


def hours(mask):
    return int(mask.reshape(-1,4).any(axis=1).sum())


def compare(site,t,field,models):
    obs = np.full(HORIZON,np.nan)
    stride = 1 if site=="MRZ" else 2
    obs[stride-1::stride] = future(field,site,t,t+HORIZON*STEP)
    ok = np.isfinite(obs)
    if hours(ok) < .8*336:
        return {}
    shape = fit(np.flatnonzero(ok),dict(observed=obs,**models),.03048)
    stats = {}
    for name in METHODS:
        residual = 100*(models[name]-obs)
        d = residual[ok]
        rec = dict(n=len(d),hours=hours(ok),full=rms(d),centred=float(np.std(d)),
                   bias=float(d.mean()),day=None,amplitude=None,timing=None)
        if hours(ok[:DAY])>=.8*24:
            rec["day"]=rms(residual[:DAY][ok[:DAY]])
        if shape["status"]=="ok":
            data = shape["estimates"]
            rec.update(timing=data[name]["error_min"],
                       amplitude=100*(data[name]["amplitude"]-data["observed"]["amplitude"]))
        stats[name]=rec
    return stats


def season(t):
    zone=ZoneInfo("America/Los_Angeles")
    offsets=[datetime.fromtimestamp(i,zone).utcoffset().total_seconds() for i in (t,t+HORIZON*STEP)]
    if offsets[0]!=offsets[1]:
        return "transition"
    return "daylight" if offsets[0]==-7*3600 else "standard"


def clocks(base,key,seal):
    t=cutoff(key)
    a,_,pa=series(base,key,"MRZ",True,seal)
    b,_,pb=series(base,key,SUPPLEMENT,True,seal)
    m=future(a,"MRZ",t,t+HORIZON*STEP)
    z=future(b,"NOAA",t,t+HORIZON*STEP)
    am=np.full(HORIZON,np.nan)
    am[1::2]=z
    ok=np.isfinite(m)&np.isfinite(am)
    result=dict(hours=hours(ok),pairs=int(ok.sum()),weather_clock=season(t),source_mrz=pa,source_amorco=pb)
    if result["hours"]<.8*336:
        return dict(result,status="unsupported")
    shape=fit(np.flatnonzero(ok),dict(mrz=m,amorco=am),.03048)
    if shape["status"]!="ok":
        return dict(result,status=shape["status"])
    paired=ok[2:]&ok[:-2]
    da=(m[2:]-m[:-2])[paired]
    db=(am[2:]-am[:-2])[paired]
    return dict(result,status="ok",later_at_amorco_min=shape["estimates"]["amorco"]["error_min"],
                delta30_r=float(np.corrcoef(da,db)[0,1]),changes=len(da),
                same_sign_fraction=float(np.mean(np.sign(da)==np.sign(db))))


def mean(values):
    return float(np.mean(values)) if values else None


def summarize(cases,site):
    cases=[r for r in cases if r["site"]==site]
    out={}
    for name in METHODS:
        m=[r for r in cases if r["method"]==name]
        a=[r for r in cases if r["method"]=="tide"]
        sf.require([r["key"] for r in a]==[r["key"] for r in m],"shared issues")
        rec=out[name]=dict(starts=len(m),readings=sum(r["n"] for r in m),
                gain_both=sum(x["full"]<b["full"] and x["centred"]<b["centred"] for x,b in zip(m,a)),
                harm=sum(x["full"]>1.05*b["full"] for x,b in zip(m,a)),
                zeros=sum(abs(r["lag"])<1.e-10 for r in m),
                mean_lag=mean([r["lag"] for r in m]))
        for label in ("full","centred","bias","day","timing","amplitude"):
            values=[r[label] for r in m if r[label] is not None]
            rec[label]=mean(values)
            if label in ("timing","amplitude","bias"):
                rec["abs_"+label]=mean(list(map(abs,values)))
            if label in ("timing","day"):
                rec["n_"+label]=len(values)
    return out


def decisions(sites):
    results={}
    companion=["Port Chicago","Richmond","San Francisco"]
    for name in METHODS[1:]:
        def improves(site):
            r=sites[site][name]
            b=sites[site]["tide"]
            return r["starts"]>=9 and r["full"]<b["full"] and r["centred"]<b["centred"]

        def qualified(site,factor):
            r=sites[site][name]
            b=sites[site]["tide"]
            return bool(improves(site) and r["gain_both"]*2>r["starts"] and
                        min(r["n_day"],r["n_timing"])>=9 and r["day"]<=factor*b["day"]
                        and r["abs_timing"]<=b["abs_timing"])

        if name=="distinct":
            transfer=qualified("Alameda",1.)
            unchanged=all(sites[s][name]==sites[s]["tide"] for s in companion)
        else:
            transfer=sum(improves(s) for s in companion)>=2
            unchanged=None
        available=all(sites[s]["tide"]["starts"]>=9 for s in GAUGES)
        main=qualified("MRZ",1.05)
        results[name]=dict(martinez=main,transfer=transfer,count=available,identical=unchanged,
                           passed=main and transfer and available and unchanged is not False)
    return results


def assess(base):
    seal=base/"sealed/clock-lock.json"
    sf.require(sf.digest(seal)==(base/"sealed/lock.sha256").read_text().strip(),"lock changed")
    lock=sf.read(seal)
    for path,sha in lock["code"].items():
        sf.require(sf.digest(HERE/path)==sha,"source changed")
    rows,targets=[],{}
    for token,r in lock["records"].items():
        if "sha256" not in r:
            continue
        f=base/"sealed"/(token+".npz")
        sf.require(sf.digest(f)==r["sha256"],"prediction changed")
        with np.load(f,allow_pickle=False) as z:
            models=dict(z)
        if same_reference(r["observed"],r["prediction"]):
            sf.require(np.array_equal(models["distinct"],models["tide"]),"same-site mutation")
        else:
            sf.require(np.array_equal(models["distinct"],models["signed"]),"transfer mismatch")
        water,_,targets[token]=series(base,r["month"],r["site"],True,lock["sealed"])
        for tag,fields in compare(r["site"],r["issue"],water,models).items():
            rows.append(dict(key=token,site=r["site"],method=tag,lag=r["fit"][tag]["shift_min"],**fields))
    gauges={key:clocks(base,key,lock["sealed"]) for key in MONTHS}
    sites={s:summarize(rows,s) for s in GAUGES}
    gates=decisions(sites)
    file=base/"cases.csv"
    with file.open("x",newline="") as stream:
        out=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)
    save(base/"clock-screen.json",dict(sites=sites,targets=targets,gauges=gauges,gates=gates,
                                    lock=sf.digest(seal),cases=sf.digest(file)))
    print(gates)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    assess(**vars(p.parse_args()))
