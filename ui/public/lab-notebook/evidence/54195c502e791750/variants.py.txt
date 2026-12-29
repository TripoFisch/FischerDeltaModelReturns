"""Apply one fixed comparison without changing flow or starting inventory."""
from collections import defaultdict
from statistics import median
from dataclasses import replace
from zipfile import ZipFile
from pathlib import Path
import csv
import json
import os
import numpy as np
from pump import distance


TYPES=("center","envelope","paired","shared","guard","minimal")
VAL=Path(os.environ["VAL"])
INPUT=Path(os.environ["RESEARCH"])/"input/extract.zip"
DRAINS=VAL/"land_drains"
AREA=VAL/"bay_drain_history_20261229/ownership.json"


def build():
    with ZipFile(INPUT) as f:
        geometry=json.loads(f.read("geometry.json"))
    points={}
    for c,line in zip(geometry["elements"],geometry["lines"],strict=True):
        if not line:continue
        for k,x in [(c["up"],line[0]),(c["down"],line[-1])]:
            points.setdefault(str(k),x)
    stations=json.loads((DRAINS/"stations.json").read_bytes())["stations"]
    areas=json.loads(AREA.read_bytes())["records"]
    owners=defaultdict(set)
    for s,d in areas.items():
        for n in d["nodes"]:owners[n].add(s)
    matched={}; excluded={}
    for code,site in sorted(stations.items()):
        section=site["subarea_name"]
        mapped=areas[section]["nodes"]
        if not all(n in points for n in mapped):
            excluded[code]="incomplete outlet geometry"
            continue
        p=[site["lon"],site["lat"]]
        ds=sorted((distance(p,points[n]),n) for n in mapped)
        d,node=ds[0]
        if d>500 or (len(ds)>1 and ds[1][0]-d<=100):
            excluded[code]="no unique nearby outlet"
            continue
        if len(owners[node])!=1 or mapped[node]["upper"]<.95:
            excluded[code]="ambiguous island"
            continue
        complete=all(len(owners[n])==1 and z["upper"]>=.95 for n,z in mapped.items())
        matched[code]=dict(node=node,area=section,distance_m=round(d,2),
             partners=sorted(n for n in mapped if n!=node) if complete else [])
    day=defaultdict(lambda:defaultdict(list))
    with (DRAINS/"measured.csv").open() as f:
        for r in csv.DictReader(f):
            code=r["station_number"]
            if code not in matched or not "1985"<=r["date"][:4]<"2004":continue
            v=float(r["ec_us_cm"])
            if np.isfinite(v) and v>0:
                day[matched[code]["node"]][r["date"][:10]].append(v)
    keep={}
    for node,dates in sorted(day.items()):
        y=defaultdict(list)
        for t,z in dates.items():y[t[:4]].append(median(z))
        if len(y)<4 or len(dates)<10:continue
        q=[median(z) for z in dates.values()]
        meta=next(v for v in matched.values() if v["node"]==node)
        keep[node]=dict(years=sorted(y),samples=len(q),minimum=min(q),maximum=max(q),
                        center=median(median(t) for t in y.values()),
                        area=meta["area"],partners=meta["partners"])
    assert "121" in keep and "115" not in keep
    return dict(matched=matched,unmatched=excluded,supported=keep)


def available(g,src,n):
    name="dicu_drain_"+n
    if name not in g.qext_names or name not in src.conc:return None
    j=g.qext_names.index(name)
    if g.qext_pool[j] or int(n)!=g.node_ids[g.qext_at[j]]:return None
    return j


def change(c,a,w,src,g,i,last):
    assert a in TYPES
    support=build()["supported"]
    sl=slice(i+1,last+1)
    groups=defaultdict(set)
    skipped=[]
    for node,z in support.items():
        if available(g,src,node) is None:
            skipped.append(node)
            continue
        if a in ("center","envelope"):
            groups[z["area"]].add(node)
        elif z["partners"] and all(available(g,src,n)!=None for n in z["partners"]):
            groups[z["area"]].update([node]+z["partners"])
    altered=src.conc.copy()
    details={}; ids=[]
    for area,values in groups.items():
        nodes=sorted(values)
        ix=[available(g,src,n) for n in nodes]
        keys=[g.qext_names[j] for j in ix]
        water=np.maximum(w.qext[sl][:,ix].astype(float),0.)
        init=np.array([src.conc[k][sl] for k in keys],float).T
        active=water>0
        volume=water.sum(1)
        prior=(water*init).sum(1)
        common=np.divide(prior,volume,out=np.zeros_like(volume),where=volume>0)
        trial=init.copy()
        blend=np.zeros_like(volume)
        for j,n in enumerate(nodes):
            if n not in support:continue
            d=support[n]
            lo,hi=d["minimum"],d["maximum"]
            v=init[:,j]
            limit=np.clip(v,lo,hi)
            if a in ("center","envelope"):
                trial[:,j]=d["center"] if a=="center" else limit
                continue
            eligible=active[:,j] & (limit!=v) & ((active & (init>=lo) & (init<=hi)).any(1))
            if a=="paired":
                trial[eligible,j]=limit[eligible]
            elif a=="minimal":
                df=common-v
                need=limit-v
                ratio=np.divide(need,df,out=np.ones_like(df),where=need*df>0)
                blend=np.maximum(blend,np.where(eligible,np.clip(ratio,0.,1.),0.))
            else:
                blend=np.maximum(blend,eligible.astype(float))
        if a=="shared":blend[:]=1.
        if a in ("shared","guard","minimal"):
            trial=init*(1-blend[:,None])+common[:,None]*blend[:,None]
        trial[~active]=init[~active]
        load=(water*trial).sum(1)
        gap=np.max(abs(load-prior)/np.maximum(1.,prior))
        if a in ("shared","guard","minimal"):assert gap<1.e-12
        record=dict(gap=gap,delta=float((load-prior).sum()*g.dt),source=float(prior.sum()*g.dt),ports={})
        for j,k in enumerate(keys):
            ids.append(k)
            col=altered[k].astype(float,copy=True)
            col[sl]=trial[:,j]
            altered[k]=col
            f=water[:,j]
            row=dict(volume=f.sum()*g.dt,changed=int((col[sl]!=init[:,j]).sum()))
            if f.sum()>0:
                row.update(original=np.average(init[:,j],weights=f),test=np.average(trial[:,j],weights=f))
            record["ports"][k]=row
        details[area]=record
    return replace(src,conc=altered),ids,dict(areas=details,unavailable=skipped)


if __name__=="__main__":
    r=build()
    Path("support.json").write_text(json.dumps(r,allow_nan=False,indent=2)+"\n")
    print("matched",len(r["matched"]),"supported",sorted(r["supported"]))
