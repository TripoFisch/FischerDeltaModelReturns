"""Check native holding threshold stages at the registered Tom Paine point."""
import json
import sys
import numpy as np

from tp_hydro_check import ROOT,STATIONS,DATES
from marsh import HERE,MC,CASES,clock,save,sha
from discovery_gauges import alignment


def obs(c):
    path=ROOT/(c+"-checked.npz")
    proof=json.loads((HERE/"tp-hydro-screen.json").read_bytes())
    assert sha(path)==proof[c]["sha256"]
    with np.load(path) as f:return {k:f[k] for k in f.files}


def models(c,a):
    stem=c+"-"+a
    p=MC/(stem+"-operations.npz")
    receipt=json.loads((HERE/(stem+"-trace.json")).read_bytes())
    assert sha(p)==receipt["operations"] and receipt["valid"]
    start,end=clock(c)
    with np.load(p) as f:
        t=f["times"]
        z=f["levels"][:,0]
        q=f["applied"]
        effective=f["effective"] if "effective" in f.files else None
        k=(t>start)&(t%900==0)
        assert np.all(np.diff(t)==300) and t[-1]==end
    assert q.shape==(len(z),4)
    assert np.isfinite(z).all() and np.isfinite(q).all()
    return t,z,q,k,effective,sha(p)


def stage(t,x,y):
    valid=np.isfinite(x+y)
    t,x,y=t[valid],x[valid],y[valid]
    n=len(t)
    if n<400 or np.ptp(t)<2*86400:return dict(pairs=n)
    d=y-x
    k=t%3600==0
    primary=(x<=2.)
    detection=(y<=2.)
    hourly=d[k]
    return dict(n=n,raw=np.sqrt(np.mean(d*d)),fluctuation=d.std(),mae=np.abs(d).mean(),bias=d.mean(),
                largest_abs=abs(d).max(),without_peak=np.sqrt(np.mean(np.delete(d,np.argmax(abs(d)))**2)),
                hourly=dict(n=k.sum(),rmse=np.sqrt(np.mean(hourly**2)),fluctuation=hourly.std()),
                model=dict(low=y.min(),mean=y.mean(),high=y.max(),sd=y.std()),
                observed=dict(low=x.min(),mean=x.mean(),high=x.max(),sd=x.std()),
                tide=alignment(t,x,y),threshold=dict(gauge=primary.sum(),model=detection.sum(),
                     both=(primary&detection).sum(),within_one_increment=(abs(y-2.)<=.01).sum()))


def analyze(c,arms):
    original=obs(c)
    start,_=clock(c)
    t=original["t"]
    h=(t-start)/3600
    x=original["TPP"]
    channels={}
    for first,last in (("TPS","TPI"),("TPI","TPP")):
        d=original[first]-original[last]
        channels[first+"-"+last]=dict(n=np.isfinite(d).sum(),minimum=np.nanmin(d),maximum=np.nanmax(d),
            average=np.nanmean(d),lower=(d<-.01).sum(),higher=(d>.01).sum())
    result=dict(observed_head=channels,arms={})
    baselines={}
    for a in arms:
        steps,z,q,mask,eff,digest=models(c,a)
        np.testing.assert_array_equal(t,steps[mask])
        commanded=-q.sum(axis=1)
        out=result["arms"][a]=dict(source=digest,windows={})
        if not baselines:baselines=dict(z=z,q=q,time=steps)
        np.testing.assert_array_equal(steps,baselines["time"])
        for band,(lo,hi) in DATES.items():
            k=(h>lo)&(h<=hi)
            out["windows"][band]=stage(t[k],x[k],z[mask][k])
        for label,k in (("warm",steps<=start),("later",steps>start)):
            diff=(q!=baselines["q"]).any(axis=1)
            now=out[label]=dict(n=k.sum(),min=z[k].min(),max=z[k].max(),
              max_diff=abs(z[k]-baselines["z"][k]).max(),
              withdrawn_instantaneous=(-300*q[k].sum(axis=0)).tolist(),
              withdrawn_effective=(-300*eff[k].sum(axis=0)).tolist() if eff is not None else None,
              changed=(k&diff).sum(),steps_on=(k&(commanded>0.)).sum(),
              steps_off=(k&(commanded==0.)).sum(),low=(k&(z<=2.)).sum(),
              high=(k&(z>2.2)).sum(),dry_band=(k&(z>=2.)&(z<=2.2)).sum())
            if now["changed"]:
                i=np.flatnonzero(k&diff)[0]
                data=[]
                for j in range(max(0,i-4),min(i+2,len(z))):
                    b=baselines["z"][j]
                    idx=np.searchsorted(t,steps[j])
                    actual=x[idx] if idx<len(t) and t[idx]==steps[j] and np.isfinite(x[idx]) else None
                    data.append([steps[j]-start,b,z[j],300*abs(q[j]-baselines["q"][j]).sum(),actual])
                now.update(first_change=steps[i]-start,history=data)
        w=out["windows"]["whole"]
        print(c,a,round(w["raw"],3),round(w["fluctuation"],3),round(w["bias"],3),
              round(w["model"]["low"],3),w["threshold"]["gauge"],w["threshold"]["model"],
              out["later"]["steps_off"],out["later"]["changed"])
    return result


def main(cases):
    results={c:analyze(c,["nbase","vmin"]) for c in (cases or CASES)}
    save("tp-hydro-levels"+("-pilot" if cases else "")+".json",results)


if __name__=="__main__":main(sys.argv[1:])
