"""Seal both older Delta fields and conditional estimates before the 06 UTC cutoff."""
import argparse
from pathlib import Path
import sys

import numpy as np

from fdmr_runner.native import Cycle
from channel_links import choose, network, reconcile
from network_stations import (START, STEP, FIRST, LAST, END, HERE, HOUR, DELTA, SITES, V,
                              confirmed, now, read, require, save, sha, snapshot)
sys.path.insert(0,str(V/"canal_pump_views_20261231"))
from pumps import columns, manifest

PREDICT=np.arange(START+STEP,END+1,STEP,dtype=np.int64)
HISTORY=np.arange(FIRST,LAST+1,STEP,dtype=np.int64)


def scripts():
    files=[HERE/k for k in ("network_stations.py","channel_links.py","paired_issue.py","evaluate.py")]
    files.extend([V/"canal_pump_views_20261231"/"pumps.py"])
    return {str(f.relative_to(V)):sha(f) for f in files}


def aligned(reach,family,ids,times):
    t,result=columns(reach,family,ids,int(times[-1]))
    pos=np.searchsorted(t,times)
    require(np.all(np.diff(t)>0) and pos[-1]<len(t),"unsupported forecast window")
    np.testing.assert_array_equal(t[pos],times)
    return {k:v[pos] for k,v in result.items()}


def array(x):
    require(x.shape==PREDICT.shape,"inconsistent forecast shape")
    return [float(a) if np.isfinite(a) and 1.<=a<=60000. else None for a in x]


def prior(x,y):
    """Each observed hour has one vote regardless of sampling frequency."""
    require(x.shape==y.shape==(100,),"pre-issue matching")
    errors=[]
    samples=[]
    for i in range(0,100,4):
        actual=x[i:i+4]
        model=y[i:i+4]
        common=np.isfinite(actual)&np.isfinite(model)
        if common.any():
            errors.append(float(np.mean(actual[common]-model[common])))
            samples.append(float(np.mean(actual[common])))
    return dict(hours=len(errors),delta=float(np.mean(errors)) if len(errors)>=18 else None,
                observed=float(np.mean(samples)) if len(errors)>=18 else None)


def issue_fields(cycle,maps,initial):
    base=Cycle(cycle)
    alt=Cycle(cycle/"versions/ours")
    reference,model=base.reaches["delta"],alt.reaches["delta"]
    require(reference.entry["now"]==model.entry["now"]=="2026-12-31T00:15Z" and
            base.index["now"]==alt.index["now"]=="2026-12-31T01:15Z","wrong original issue")
    points=confirmed(maps)
    catalog=reconcile(model,reference,points)
    info,readings,invalid=snapshot(initial)
    require(info["prior"] and info["saved_at"]<START,"late input")
    fields={}
    for tag,reach in (("model",model),("reference",reference)):
        ids=[catalog[k][tag]["index"] for k in SITES]
        fields[tag]=aligned(reach,"quality",{"ec":ids},np.r_[HISTORY,PREDICT])["ec"]
    flow=aligned(model,"flow",{key:list(range(len(model.geometry["elements"])))
                               for key in ("flow_up","flow_down","area")},HISTORY)
    water=network(model.geometry,flow)
    permitted=[]
    for j,key in enumerate(SITES):
        r=catalog[key]
        data=readings[key]
        observations=np.array([data.get(int(t),(np.nan,0))[0] for t in HISTORY])
        r["prior"]=prior(observations,fields["model"][:100,j])
        r["readings"]=len(data)
        r["rejected"]=len(invalid[key])
        r["last_acquired"]=max((p[1] for p in data.values()),default=None)
        r["last_time"]=max(data,default=None)
        if r["eligible"] and r["prior"]["delta"] is not None and r["cohort"]=="other":
            permitted.append(key)
    payload={}
    for j,key in enumerate(SITES):
        r=catalog[key]
        if not r["eligible"]:
            continue
        x=fields["model"][100:,j]
        arms=dict(model=array(x),reference=array(fields["reference"][100:,j]))
        require(all(any(z is not None for z in y) for y in arms.values()),"missing model")
        t=r["last_time"]
        if t is not None and 0<START-t<=12*HOUR:
            arms["persistence"]=array(np.full_like(x,readings[key][t][0]))
        if r["prior"]["delta"] is not None:
            arms["mean"]=array(np.full_like(x,r["prior"]["observed"]))
            arms["local"]=array(x+r["prior"]["delta"])
        link=choose(key,catalog,permitted,water)
        r["transfer"]=link
        if link:
            for name in ("directed","geographic"):
                donor=link[name]
                require(donor in permitted and key!=donor and r["channel"]!=catalog[donor]["channel"],
                        "self observation used")
                arms[name]=array(x+catalog[donor]["prior"]["delta"])
        r["support"]={name:sum(a is not None for a in rows) for name,rows in arms.items()}
        payload[key]=arms
    # Keep measured values private, including discrepancy estimates.
    summary={k:{**v,"prior":{"hours":v["prior"]["hours"]}} for k,v in catalog.items()}
    estimates=dict(targets=PREDICT.tolist(),sites=payload,locations=catalog)
    proof=dict(model=manifest(alt),reference=manifest(base),station_catalog=sha(maps/"metadata.json"),
           source=info,observations=sha(initial/"sources.json"),delta=DELTA,start=START,end=END,
           algorithms=scripts(),mapping=summary,donors=permitted,targets=len(PREDICT))
    return estimates,proof


def freeze(cycle,maps,initial,out,*,verify=False):
    payload,report=issue_fields(cycle,maps,initial)
    path=out/"values.json"
    lock=HERE/"receipt.json"
    if verify:
        earlier=read(lock)
        require(earlier.pop("file")==sha(path) and read(path)==payload,"changed fields")
        require(earlier.pop("sealed")<START and earlier==report,"changed proof")
    else:
        require(now()<START,"issue closed")
        out.mkdir(mode=0o700,exist_ok=False)
        save(path,payload)
        at=now()
        require(report["source"]["saved_at"]<=at<START,"late issue")
        save(lock,dict(**report,file=sha(path),sealed=at))
    print(sha(path),sha(lock),read(lock)["sealed"])


def locked(out):
    proof=read(HERE/"receipt.json")
    require(proof["algorithms"]==scripts() and proof["file"]==sha(out/"values.json") and
            proof["source"]["saved_at"]<=proof["sealed"]<START,"corrupt issue")
    payload=read(out/"values.json")
    np.testing.assert_array_equal(PREDICT,payload["targets"])
    require(sorted(payload["sites"])==[k for k in SITES if proof["mapping"][k]["eligible"]],
            "changed population")
    return payload,proof


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("cycle","maps","initial","out"):
        p.add_argument(name,type=Path)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    freeze(a.cycle,a.maps,a.initial,a.out,verify=a.verify)
