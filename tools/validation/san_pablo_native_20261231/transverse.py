"""Test lateral versus longitudinal storage on connected survey sections."""
from functools import lru_cache
from pathlib import Path
import argparse
import json
import numpy as np

from pilot import N, network, require
from sweep import PANEL, current_rows, integrate, sector, starts
from fresh import remedy

GEOMETRIES = ("seven", "along", "across", "deeper", "shared", "fine")
REMEDIES = ("single", "pablo_ramp", "full_pablo_ramp", "banks")


def shape(z,w,p):
    return tuple(arr.tolist() for arr in (z,w,p))


@lru_cache
def waterway(folder, mode):
    """Redistribute cross-sectional storage, conserving area times length."""
    require(mode in GEOMETRIES,"unknown arm")
    n,links = network(folder,"single")
    k = 1
    dx = links[k][2]/7
    rough = N[k]
    marks = [1,*range(n,n+6),2]
    n += 6
    largest = 0.
    lengths = []
    data = np.load(folder/"transects.npz")
    for j,(left,right) in enumerate(zip(marks,marks[1:])):
        (z,w,p),_ = sector(folder,j,False)
        z,w,p = map(np.array,(z,w,p))
        cut = 4. if mode=="deeper" else 1.6
        pivot = np.searchsorted(z,-cut)
        require(z[pivot]==-cut, "survey break")
        side = np.maximum(w-w[pivot],0.) if mode!="seven" else np.zeros_like(w)
        thalweg = shape(z,w-side,p-side)
        mid=n
        n+=1
        deep = (left,mid,dx/2,rough,[thalweg]*3)
        if j==0:
            links[k]=deep
        else:
            links.append(deep)
        links.append((mid,right,dx/2,rough,[thalweg]*3))
        total=dx*(w-side)
        if mode=="seven":
            continue
        frac = 1. if mode=="along" else .5 if mode=="shared" else 0.
        zside=z[pivot:]
        if frac>0:
            b = side[pivot:]*frac
            bank=shape(zside,b,b)
            links.append((left,right,dx,rough,[bank]*3))
            total+=frac*dx*side
        if frac<1:
            raw = data[f"profile_1_{j}"]
            x = data["cross_m"]
            ok = (raw[:,2]>0)&(raw[:,0]>=-cut)
            portions=np.array([sum(ok&(x<0)),sum(ok&(x>=0))],float)
            require(portions.sum()>0,"absent side")
            portions /= portions.sum()
            span = side[np.searchsorted(z,0.)]
            require(span>0., "zero transverse span")
            for part in portions:
                if part==0:
                    continue
                travel=part*span
                b=(1-frac)*dx*side[pivot:]/span
                arm=shape(zside,b,b)
                links.append((mid,n,float(travel),rough,[arm]*3))
                lengths.append(float(travel))
                n+=1
                total[pivot:]+=travel*b
        expected=np.trapezoid(dx*w,z)
        actual=np.trapezoid(total,z)
        err=max(float(np.max(np.abs(total-dx*w)/np.maximum(dx*w,1.))),
                float(abs(actual-expected)/expected))
        require(err<1e-6,"storage identity")
        largest=max(err,largest)
    return (n,links),dict(relative_error=largest,transverse_m=lengths,links=len(links))


def test(folder,case,arm):
    if arm in REMEDIES:
        return remedy(folder,case,arm)
    shape,_=waterway(folder,arm)
    return integrate(shape,case["wave"],case["flows"],8 if arm=="fine" else 4)


def summary(rows,arms):
    output={}
    for arm in arms[1:]:
        eligible=[]
        for c in rows:
            tested=c["trace"]
            if not all(a in tested for a in ("single",arm)):
                continue
            # Restrict each comparison to starts shared with its single control.
            eligible.append({**c,"trace":{a:tested[a] for a in ("single",arm)}})
        if eligible:
            output[arm]=score(eligible,arm)
    both=[r["trace"] for r in rows if {"across","fine"}.issubset(r["trace"])]
    if both:
        diff=np.stack([v["fine"][292::4,:2]-v["across"][292::4,:2] for v in both])
        output["clock"]=dict(starts=len(both),rms_cm=float(100*np.mean(diff*diff)**.5))
    return output


def score(rows,arm):
    from pilot import evaluate
    from sweep import METERS
    actual=np.stack([c["measured"] for c in rows])
    obs=np.isfinite(actual)
    pred={k:np.stack([c["trace"][k][292::4,:2] for c in rows]) for k in ("single",arm)}
    pred["local"]=np.stack([c["local"] for c in rows])
    out={"14d":evaluate(actual,pred,269,obs),
         "day14":evaluate(actual[:,-24:],{k:v[:,-24:] for k,v in pred.items()},20,obs[:,-24:])}
    short={k:v[:,:48] for k,v in pred.items()}
    if "noaa" in rows[0]:
        short["noaa"]=np.stack([c["noaa"] for c in rows])
        out["posted"]=evaluate(actual[:,:48],short,40,np.stack([c["posted"] for c in rows])[:,:,None])
    out["48h"]=evaluate(actual[:,:48],short,40,obs[:,:48])
    out["current"]={m:{tag:current_rows(rows,m,f) for f,tag in [(False,"all"),(True,"depth")]} for m in METERS}
    return out


def replay(folder):
    result=dict(transects={m:waterway(folder,m)[1] for m in GEOMETRIES})
    arms=(*REMEDIES,*GEOMETRIES)
    for group in PANEL:
        rows=[]
        excluded={}
        bounds={arm:[] for arm in arms}
        for day,case in starts(folder,group):
            if isinstance(case,str):
                excluded[day]=case
                continue
            case["trace"]={}
            for arm in arms:
                try:
                    arr,checks=test(folder,case,arm)
                except (ValueError,RuntimeError) as exc:
                    excluded[day+"-"+arm]=str(exc)[:180]
                    continue
                case["trace"][arm]=arr
                bounds[arm].append(checks)
            rows.append(case)
        report=summary(rows,arms)
        report["excluded"]=excluded
        report["checks"]={k:dict(success=len(v),depth_m=min(c["depth_m"] for c in v),
                                boundary_m=max(c["boundary_m"] for c in v),
                                closure_m3s=max(c["closure_m3s"] for c in v))
                          for k,v in bounds.items() if v}
        result[group]=report
        print(group,report["checks"],flush=True)
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("study",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    with args.out.open("x") as f:
        json.dump(replay(args.study),f,allow_nan=False,indent=2)
        f.write("\n")
