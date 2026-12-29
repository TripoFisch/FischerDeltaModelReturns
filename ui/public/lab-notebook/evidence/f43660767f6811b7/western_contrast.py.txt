"""Paired salinity and stage gradients on the previously unsealed western sites."""
import json
from collections import Counter
import numpy as np

from marsh import CASES,HERE,MC,clock,save
from western_freeze import ARMS,POSITIONS,SITES
from western_score import observations
from fetch_western_holdout import FOLDER,verify

def pattern(hours,x):
    basis=hours*2*np.pi/12.4206012
    m=np.column_stack([np.ones(len(x)),hours/336,np.cos(basis),np.sin(basis)])
    c=np.linalg.lstsq(m,x,rcond=None)[0]
    return dict(mean=x.mean(),amplitude=np.hypot(*c[2:]),mean_start=c[0],trend_14d=c[1])


def diagnostics(t,y,z,held):
    ok=np.isfinite(y).all(axis=1)
    assert z.shape==y.shape and np.isfinite(z).all()
    out=dict(n=ok.sum())
    if ok.sum()<96:return out
    a=y[:,1]-y[:,0]
    b=z[:,1]-z[:,0]
    gaps=b-a
    rms=lambda x:np.sqrt(np.mean(x*x))
    out["observed"]=pattern(t[ok],a[ok])
    out["modeled"]=pattern(t[ok],b[ok])
    out["stations"]=[dict(measured=pattern(t[ok],u[ok]),modeled=pattern(t[ok],v[ok]))
                     for u,v in zip(y.T,z.T)]
    out["difference"]=gaps[ok].mean()
    out["rmse"]=rms(gaps[ok])
    if np.isfinite(held):out["hold"]=rms(a[ok]-held)
    e=0.
    f=0.
    n=0
    for left in range(0,325,25):
        h=gaps[ok&(t>left)&(t<=left+25)]
        if len(h)<90:continue
        e+=len(h)*h.mean()**2
        f+=np.sum((h-h.mean())**2)
        n+=len(h)
    if n:
        out.update(n_complete=n,mean_fraction=e/(e+f),within_rms=np.sqrt(f/n),mean_rms=np.sqrt(e/n))
    for name,start,end in (("start",0,1),("first",0,48),("late",168,336)):
        ix=ok&(t>start)&(t<=end)
        if ix.sum():out[name]=[ix.sum(),gaps[ix].mean(),rms(gaps[ix])]
    return out


def evaluate(c,logs):
    issue,end=clock(c)
    t=np.arange(issue+900,end+1,900)
    d=[observations(c,s,t,logs)[0] for s in SITES]
    series={}
    for freq,field,key in (("E","ec","event"),("H","ec","hourly"),("E","raw","unscreened"),("E","stage","level")):
        series[key]=np.column_stack([a[freq][field] for a in d])
    series["narrow"]=series["event"]*[1.03,.97]
    r={}
    for arm in ARMS:
        with np.load(FOLDER/(c+"-"+arm+"-frozen.npz")) as w:
            np.testing.assert_array_equal(t,w["t"])
            for j,position in enumerate(POSITIONS):
                row=r.setdefault(position,{}).setdefault(arm,{})
                for k,y in series.items():
                    z=w["own" if k=="level" else "ec"][:,[j,j+2]]
                    freq="H" if k=="hourly" else "E"
                    held=d[1][freq]["hold"]-d[0][freq]["hold"] if k in ("event","hourly","unscreened") else np.nan
                    row[k]=diagnostics((t-issue)/3600,y,z,held)
    return r


def main():
    logs=json.loads((FOLDER/"verification.json").read_bytes())
    assert logs["frozen"]==verify()
    data={c:evaluate(c,logs) for c in CASES}
    report={}
    for p in POSITIONS:
        for arm in ARMS:
            result=report.setdefault(p,{})[arm]={}
            for key in ("event","hourly","level","unscreened","narrow","without_nov02"):
                w=[x[p][arm]["event" if key=="without_nov02" else key]
                   for c,x in data.items() if key!="without_nov02" or c!="nov02"]
                w=[r for r in w if r["n"]>=96]
                assert len(w)>=4
                info=result[key]=dict(pairs=len(w),smaller=sum(v["difference"]<0 for v in w),
                      rmse=np.mean([v["rmse"] for v in w]),gap=np.mean([v["difference"] for v in w]),
                      low_frequency=sum(v.get("mean_fraction",0)>.75 for v in w),
                      starts=np.mean([v["first"][1] for v in w]),ends=np.mean([v["late"][1] for v in w]),
                      measured=np.mean([v["observed"]["mean"] for v in w]),
                      simulated=np.mean([v["modeled"]["mean"] for v in w]),
                      tide=np.mean([v["observed"]["amplitude"] for v in w]),
                      simulated_tide=np.mean([v["modeled"]["amplitude"] for v in w]))
                if all("hold" in v for v in w):
                    info.update(hold=np.mean([v["hold"] for v in w]),
                                wins=sum(v["rmse"]<v["hold"] for v in w))
    save("western-contrast.json",dict(aggregate=report,periods=data))
    for c in CASES:
        d=data[c]["agency"]["base"]["event"]
        print(c,d["n"],d["difference"],d["mean_fraction"],d["first"],d["late"])
    print(report["agency"]["base"]["event"])


if __name__=="__main__":
    main()
