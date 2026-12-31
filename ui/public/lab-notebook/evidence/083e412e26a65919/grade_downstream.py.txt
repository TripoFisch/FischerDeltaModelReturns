"""Paired hydraulic error, tidal amplitude and phase on the Sutter to Cache pathway."""
from pathlib import Path
import json
import sys

import numpy as np

from direction import coverage
from gate_check import inputs,confirm,write, rms
from get_meter import sha, DATES
from get_downstream import parse, SITES
from fork_project import SITES as PREVIOUS

M2 = 12.4206
PERIODS = (M2,12.,23.9345,25.8193)


def harmonic(x, mask):
    hours = .25*(1+np.flatnonzero(mask))
    columns = [np.ones(len(hours)),(hours-168)/168]
    for period in PERIODS:
        a = hours*(2*np.pi/period)
        columns.extend((np.cos(a),np.sin(a)))
    coef,_,rank,_ = np.linalg.lstsq(np.column_stack(columns),x[mask],rcond=None)
    assert rank==len(columns)
    return complex(coef[2],coef[3])


def delay(current,reference):
    return float(np.angle(current*np.conjugate(reference))*M2/(2*np.pi))


def records(label,s,site,signals,mask,signed):
    for name,values in signals.items():
        for j,k in enumerate(("discharge","stage")):
            x,y = values[:,j],signals["measured"][:,j]
            margin = x[mask]-y[mask]
            hx,hy = harmonic(x,mask),harmonic(y,mask)
            oriented = j or signed
            yield dict(start=label,station=s,where=site,method=name,quantity=k,
                       n=int(mask.sum()),week1=int(mask[:672].sum()),week2=int(mask[672:].sum()),
                       supported=coverage(mask),bias=float(margin.mean()) if oriented else None,
                       rmse=rms(margin-margin.mean() if j else margin) if oriented else None,
                       sd=float(x[mask].std()),m2=abs(hx),m2_difference=abs(hx)-abs(hy),
                       crest_hour=delay(hx,1.)%M2 if oriented else None,
                       late_hours=delay(hx,hy) if oriented else None)


def transfers(label,series,masks,allow):
    for upstream,downstream in (("SUT","MIR"),("MIR","RYF"),("SGG","RYF")):
        valid = masks[upstream] & masks[downstream]
        for j,k in enumerate(("discharge","stage")):
            for name in ("measured","base","dsm"):
                a = harmonic(series[upstream][name][:,j],valid)
                b = harmonic(series[downstream][name][:,j],valid)
                sign = allow.get(upstream,True) and allow[downstream]
                yield dict(start=label,first=upstream,second=downstream,quantity=k,method=name,
                           n=int(valid.sum()),supported=coverage(valid),first_m2=abs(a),second_m2=abs(b),
                           ratio=abs(b)/abs(a),second_late_hours=delay(b,a) if j or sign else None)


def pool(rows):
    groups = {}
    for r in rows:
        if r["supported"] and r["rmse"] is not None:
            key = tuple(r[k] for k in ("station","where","method","quantity"))
            groups.setdefault(key,[]).append(r)
    for (s,site,m,k),items in groups.items():
        n = sum(r["n"] for r in items)
        yield dict(station=s,where=site,method=m,quantity=k,n=n,starts=len(items),
                   rmse=(sum(r["n"]*r["rmse"]**2 for r in items)/n)**.5)


def grade(source,out,forks,meter):
    info = json.loads((out/"receipt.json").read_bytes())
    signed = json.loads((out/"signs.json").read_bytes())
    for f,proof in signed["pages"].items():
        assert sha(source/f)==proof["sha256"]
    allow = signed["signed_comparison"]
    rows, wet = [], []
    for label in DATES:
        t, base, old, strong = inputs(forks,meter,label)
        confirm(label,base,old,strong)
        obs,_ = parse(json.loads((source/(label+".json")).read_bytes()),t)
        p = out/(label+".npz")
        assert sha(p)==info["cases"][label]["predictions"]
        sut = list(PREVIOUS).index("SUT")
        signals = {"SUT":dict(measured=old["SUT"],base=base["base"][:,sut],dsm=base["dsm"][:,sut])}
        masks = {"SUT": np.isfinite(old["SUT"]).all(axis=1)}
        with np.load(p,allow_pickle=False) as field:
            np.testing.assert_array_equal(t,field["t"])
            for s in SITES:
                masks[s] = np.isfinite(obs[s,20]+obs[s,1]+obs[s,21])
                for site in ("site","center"):
                    pred = field[s+"_"+site]
                    dataset = dict(measured=np.column_stack([obs[s,20],obs[s,1]]),
                                   base=pred[:,0,:],dsm=pred[:,1,:])
                    if site=="site":
                        signals[s] = dataset
                    rows.extend(records(label,s,site,dataset,masks[s],allow[s]))
        wet.extend(transfers(label,signals,masks,allow))
    write(out/"quarter_hours.csv",rows)
    write(out/"links.csv",wet)
    write(out/"pooled.csv",list(pool(rows)))


if __name__=="__main__":
    grade(*(Path(p) for p in sys.argv[1:]))
