"""Measure the blind panel and development contrasts without changing fits."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from tide_files import GAUGES, HERE, STEP, save, series, sf
from tide_transfer import ARMS, DAY
from hindcast_data import future, panel
from tidefit import fit

METHODS = ("tide",)+ARMS


def rms(x):
    return float(np.sqrt(np.mean(x**2)))


def score(row,field,dest,token):
    path = dest/(token+".npz")
    sf.require(sf.digest(path)==row["sha256"],"forecast receipt")
    with np.load(path,allow_pickle=False) as src:
        models = dict(src)
    t,n,site = row["t"],row["steps"],row["site"]
    interval = 1 if site=="MRZ" else 2
    y = future(field,site,t,t+n*STEP)
    ids = np.arange(interval-1,n,interval)
    sf.require(len(y)==len(ids),"verification clock")
    observed = np.full(n,np.nan)
    observed[ids] = y
    ok = np.isfinite(observed)
    grid = np.arange(n)
    periods = dict(full=grid<n,day=grid<DAY,week1=grid<7*DAY,week2=grid>=7*DAY)
    supported = {key:bool(ok[mask].reshape(-1,4).any(axis=1).mean()>=.8) for key,mask in periods.items()}
    if not supported["full"]:
        return []
    valid = np.flatnonzero(ok)
    shape = fit(valid,dict(observed=observed,**models),.03048)
    # Diagnostic strata use the same observed extremes for every method.
    lower,upper = np.quantile(y[np.isfinite(y)],[.25,.75])
    speed = np.abs(np.gradient(models["tide"]))
    extra = dict(high=observed>=upper,low=observed<=lower,fast=speed>=np.quantile(speed[ok],.75))
    rows = []
    for name in METHODS:
        d = (models[name]-observed)*100
        tag = row["fit"]["fits"].get(name,{"status":"reference"})["status"]
        rec = dict(site=site,key=row["key"],group=row["group"],method=name,status=tag,
                   points=int(ok.sum()),hours=int(ok.reshape(-1,4).any(axis=1).sum()))
        for label,which in {**periods,**extra}.items():
            rec[label] = rms(d[ok & which]) if supported.get(label,True) else None
        rec.update(bias=float(d[ok].mean()),centred=float(d[ok].std()),timing=None,amplitude=None)
        if shape["status"]=="ok":
            z = shape["estimates"]
            rec.update(timing=z[name]["error_min"],amplitude=100*(z[name]["amplitude"]-z["observed"]["amplitude"]))
        rows.append(rec)
    return rows


def panel_rows(base,blind,folder,store):
    region = "blind" if blind else "development"
    path = HERE/(region+"-lock.json")
    dest = base/region
    sf.require(sf.digest(path)==sf.digest(dest/path.name),"locked forecasts")
    lock = sf.read(path)
    for f,sha in lock["code"].items():
        sf.require(sf.digest(HERE/f)==sha,"code changed")
    records,sources = [],{}
    for site in GAUGES:
        if not blind:
            field = panel(store,folder/"noaa",site)[0][0]
        for token,row in lock["records"].items():
            if row["site"]!=site or "sha256" not in row:
                continue
            if blind:
                field,_,sources[token] = series(base,row["key"],site,True,lock["sealed"])
            records.extend(score(row,field,dest,token))
    return records, sources


def rollup(rows):
    out = {"starts":len(rows),"points":sum(r["points"] for r in rows),
           "fallback":sum(r["status"] not in ("ok","reference") for r in rows)}
    for metric in ("full","day","week1","week2","high","low","fast","centred","bias","timing","amplitude"):
        x = [r[metric] for r in rows if r[metric] is not None]
        out[metric]=float(np.mean(x)) if x else None
        if metric in ("bias","timing","amplitude"):
            out["abs_"+metric]=float(np.mean(np.abs(x))) if x else None
        if metric in ("day","timing"):
            out["n_"+metric]=len(x)
    return out


def summarize(records,site,group):
    cases = [r for r in records if r["group"]==group and r["site"]==site]
    by = {k:{r["key"]:r for r in cases if r["method"]==k} for k in METHODS}
    out = {k:rollup(list(by[k].values())) for k in METHODS}
    for m in ARMS:
        sf.require(by[m].keys()==by["tide"].keys(),"paired starts")
        pairs = [(by[m][k],by["tide"][k]) for k in by[m]]
        out[m]["both"] = sum(a["full"]<b["full"] and a["centred"]<b["centred"] for a,b in pairs)
        out[m]["harm"] = sum(a["full"]>1.05*b["full"] for a,b in pairs)
    return out


def test(sites,name):
    def gain(site):
        m = sites[site][name]
        c = sites[site]["tide"]
        return m["starts"]>=9 and max(m["full"]-c["full"],m["centred"]-c["centred"])<0

    m,c = sites["MRZ"][name],sites["MRZ"]["tide"]
    gates = dict(count=min(s[name]["starts"] for s in sites.values())>=9,
                 improved=gain("MRZ"),majority=2*m["both"]>m["starts"],
                 transfer=sum(gain(s) for s in sites if s!="MRZ")>=2,
                 day=m["n_day"]>=9 and m["day"]<=1.05*c["day"],
                 timing=m["n_timing"]>=9 and m["abs_timing"]<=c["abs_timing"])
    return dict(gates=gates,passes=all(gates.values()))


def assess(base,folder,store,dest):
    a,_ = panel_rows(base,False,folder,store)
    b,targets = panel_rows(base,True,folder,store)
    rows = a+b
    groups = {g:{s:summarize(rows,s,g) for s in GAUGES} for g in ("early","challenge","independent")}
    gates = {key:test(groups["independent"],key) for key in ARMS}
    dest.mkdir(parents=True)
    with (dest/"starts.csv").open("x",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    save(dest/"screen.json",dict(groups=groups,gates=gates,targets=targets,paired=sf.digest(dest/"starts.csv")))
    print(gates)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("base","folder","store","dest"):
        p.add_argument(name,type=Path)
    assess(**vars(p.parse_args()))
