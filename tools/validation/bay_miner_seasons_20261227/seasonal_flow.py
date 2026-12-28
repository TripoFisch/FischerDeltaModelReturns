"""Predeclared seasonal diagnostics on shared flow and stage targets."""
from pathlib import Path
import json
import sys
import numpy as np

from salt_bends import BASE,HERE,MODES,CASES,report
from salt_bends import sha,sensors
STATIONS=sensors.STATIONS

sys.path[:0]=[str(BASE/"bay_gate_wave_20261227"),str(BASE/"bay_slough_energy_20261227")]
import opening
import bridge
from opening import observed,hydro,hm

SITES={s:k for s,k in opening.SITES.items()if s in STATIONS}
BANDS={"all":(0,336),"1-2":(0,48),"3-5":(48,120),"6-10":(120,240),"11-14":(240,336)}


def observations():
    raw=HERE/"seasonbend-sensors.npz"
    rec=json.loads(raw.with_suffix(".json").read_bytes())
    prior=BASE/"bay_clock_20261227/history-source.json"
    assert rec["database"]==json.loads(prior.read_bytes())["november"]["sha256"]
    files=[prior,HERE/"sensors.py",raw,*[BASE/"bay_seasons_20261227"/(k+".json") for k in CASES]]
    assert rec["hashes"]=={p.name:sha(p)for p in files}
    with np.load(raw,allow_pickle=False) as f:
        return dict(f)


def load(case):
    water={}
    budgets={}
    paths=[]
    for name in MODES:
        p,out,prior=report(case,name)
        paths.append(p)
        with np.load(p.with_suffix(".npz"),allow_pickle=False) as f:
            x={k:(a.astype(float) if a.dtype.kind=="f" else a)for k,a in f.items()}
        x["origin"]=out["origin"]
        assert np.array_equal(x["t"],np.arange(out["origin"],out["end"]+1,300))
        if name!="control":
            for k in ("t","ids","edges","xnodes"):
                assert np.array_equal(x[k],water["control"][k])
        assert x["v"].min()>0
        local=hydro.storage(x,False)["unclosed"]
        _,terms=bridge.resolve(x,False)
        inner=hydro.stat(terms["residual"])
        budgets[name]=dict(minimum=out["minimum"],local=local,inner=inner,
                           passed=all(b["rms"]<.01 and b["peak"]<1 for b in (local,inner)))
        water[name]=x
    return water,budgets,paths


def metrics(y,data,stage,t=None):
    err=data-y
    bias=float(err.mean())
    if stage:
        err-=bias
    out=dict(bias=bias,rms=float(np.mean(err**2)**.5),mae=float(abs(err).mean()))
    if not stage:
        out.update(wrong=int(((data<0)!=(y<0)).sum()),false_up=int(((data<0)&(y>=0)).sum()))
    if t is not None and len(t)>=288 and np.ptp(t)>=72*3600 and np.ptp(data)>0 and np.ptp(y)>0:
        out["cycle"]=hm.cycle(t,data,y)
    return out


def evaluate():
    history=observations()
    paths=[HERE/"seasonbend-sensors.json",Path(__file__),Path(bridge.__file__),Path(opening.__file__),
           Path(hydro.__file__),Path(hm.__file__),HERE/"salt_bends.py"]
    scores={}
    pooled={}
    alerts=[]
    for case in CASES:
        water,budgets,files=load(case)
        paths.extend(files)
        main=water["control"]
        ix=(main["t"]>main["origin"])&(main["t"]%900==0)
        t=main["t"][ix]
        h=(t-main["origin"])/3600
        assert len(t)==1344
        scores[case]=event={"budgets":budgets}
        for attr,field in (("q","discharge"),("z","gage_height")):
            stage=attr=="z"
            event[attr]={}
            gauges={}
            for s,ch in SITES.items():
                a=history[case+"_"+s+"_"+field]
                y,hold=observed(t,a)
                j=list(main["ids"]).index(ch)
                row={k:w[attr][ix,j].mean(axis=1)for k,w in water.items()}
                row["DSM2"]=main["ref_z" if stage else "ref"][ix,j].mean(axis=1)
                if hold is not None:
                    row["hold"]=np.full(len(t),hold)
                gauges[s]=(y,row)
            if not stage:
                split=[gauges[s]for s in ("SUT","SSS","SDC")]
                gauges["sum"]=(sum(x[0]for x in split),{k:sum(x[1][k]for x in split)
                              for k in split[0][1]if all(k in x[1]for x in split)})
            for station,(y,methods) in gauges.items():
                output=event[attr][station]={}
                for band,(low,high) in BANDS.items():
                    valid=(h>low)&(h<=high)&np.isfinite(y)
                    n=int(valid.sum())
                    output[band]=r=dict(n=n,supported=n>=24,
                      covered=bool(n>=(high-low)*3 and np.any(valid&(h<=168)) and np.any(valid&(h>168))))
                    if not n:
                        continue
                    for method,series in methods.items():
                        assert np.isfinite(series[valid]).all()
                        r[method]=metrics(y[valid],series[valid],stage,t[valid]if band=="all"else None)
                    if n>=24:
                        for mode in MODES[1:]:
                            c,b=r["control"],r[mode]
                            delta=(b.get("wrong",0)-c.get("wrong",0))/n
                            if b["rms"]>c["rms"]*1.05 or delta>.05:
                                alerts.append([case,attr,station,band,mode,b["rms"]/c["rms"],delta])
                    if band=="all" and not stage:
                        pooled.setdefault(station,[]).append((y[valid],{k:v[valid]for k,v in methods.items()}))
    totals={}
    for s,rows in pooled.items():
        y=np.concatenate([r[0]for r in rows])
        totals[s]=dict(n=len(y),**{k:metrics(y,np.concatenate([r[1][k]for r in rows]),False)
                     for k in rows[0][1]if all(k in r[1]for r in rows)})
    return dict(scores=scores,totals=totals,alerts=alerts,hashes={p.name:sha(p)for p in paths})
