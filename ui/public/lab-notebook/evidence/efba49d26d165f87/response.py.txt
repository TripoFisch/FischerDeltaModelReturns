"""Distinguish a prior-only heat estimate from a measured-air hindcast."""
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/p) for p in ("bay_marsh_cooling_20261228","bay_marsh_air_20261228")]
import weather_check
import cooling
from cooling import DAY,H,BANDS,SITES,adjust,outlook,prepare,sha
from fish_inputs import SPEC,tomllib,classes
from cold import matrix

METHODS=("hold","season","held_air","season_air","observed_air")


def daily(a,t):
    """Fourteen daily means ending at t, all right closed and in order."""
    sel=(a[:,0]%H==0)&(a[:,0]>t-14*DAY)&(a[:,0]<=t)
    hrs=a[sel]
    idx=13-((t-hrs[:,0])//DAY).astype(int)
    count=np.bincount(idx,minlength=14)
    assert np.all(count<=24)
    mean=np.bincount(idx,weights=hrs[:,1],minlength=14)/np.maximum(count,1)
    mean[count<18]=np.nan
    return mean


def fit(water,air):
    """Daily temperature gain under an effective atmospheric heat exchange."""
    x=air[1:]-water[:-1]
    y=np.diff(water)
    good=np.isfinite(x)&np.isfinite(y)
    result=dict(n=int(good.sum()))
    if good.sum()<10 or not np.isfinite(water[-1]+air[-1]):
        return dict(result,skipped="prior coverage")
    design=np.column_stack((x[good],np.ones(good.sum())))
    (k,flux),_,rank,_=np.linalg.lstsq(design,y[good],rcond=None)
    result.update(k=float(k),offset=float(flux))
    if rank<2 or not 0<k<1:
        result["skipped"]="unidentified or unstable response"
    return result


def advance(model,initial,forcing):
    w=initial
    result=[]
    for x in forcing:
        w+=model["k"]*(x-w)+model["offset"]
        result.append(w)
    return np.array(result)


def forecast(w,a,t,donors,site):
    water,air=daily(w,t),daily(a,t)
    params=fit(water,air)
    if "skipped"in params:
        return params,None
    predicted=adjust(w,t,donors,site)
    if predicted is None:
        return dict(params,skipped="prior donors or water history"),None
    held,mean,_,season=predicted.reshape(14,24,4).mean(axis=1).T
    unchanged=np.full(14,air[-1])
    displaced=unchanged+season-mean
    return params,np.column_stack((held,season,advance(params,water[-1],unchanged),
                                    advance(params,water[-1],displaced)))


def band(rows,spec):
    temp=np.vstack([r[2] for r in rows])
    dates=np.array([r[0]+r[1]*DAY for r in rows])
    sal=np.vstack([r[3]for r in rows])
    true=classes(sal[:,0],temp[:,0],spec)["green_both"]
    methods={k:classes(sal[:,1],temp[:,i+1],spec)["green_both"] for i,k in enumerate(METHODS)}
    scores={}
    for i,m in enumerate(METHODS):
        err=temp[:,i+1]-temp[:,0]
        scores[m]=dict(mae=float(abs(err).mean()),rms=float((err@err/len(err))**.5),bias=float(err.mean()))
    return dict(n=len(rows),temperature=scores,flags=matrix(true,methods,dates))


def evaluate():
    _,starts,data,pool,_,files=prepare()
    weather,_,issues,extra=weather_check.read()
    assert starts==issues
    air=weather["ndbc_SFXC1_air_temperature"]
    profiles,_=outlook.sc.observations()
    spec=tomllib.loads(SPEC.read_text("utf8"))
    scores={}
    for s in SITES:
        history={}
        records=[]
        w=data[s]
        _,salt=outlook.roll(profiles[s+"_salinity"],"salinity")
        means={(t,d):x[:,[0,2]].mean(axis=0)for t,d,x in salt}
        for t in starts:
            params,p=forecast(w,air,t,pool[t],s)
            history[str(t)]=params
            if p is None:
                continue
            synthetic=[]
            for a in (w,air):
                future=a.copy()
                future[future[:,0]>t,1]=1e6
                synthetic.append(future)
            check,copy=forecast(*synthetic,t,pool[t],s)
            assert params==check
            np.testing.assert_array_equal(p,copy)
            # Future observations appear only in verification and this explicit hindcast.
            future=daily(air,t+14*DAY)
            observed=advance(params,daily(w,t)[-1],future)
            truth=daily(w,t+14*DAY)
            full=np.column_stack((truth,p,observed))
            for day,row in enumerate(full,1):
                if np.isfinite(row).all()and (t,day)in means:
                    records.append((t,day,row,means[t,day]))
        scores[s]=dict(issues=history,bands={})
        for label,(lo,hi)in BANDS.items():
            rows=[r for r in records if lo<=r[1]<=hi]
            if rows:
                scores[s]["bands"][label]=band(rows,spec)
    files.update(extra)
    for p in (Path(__file__),SPEC,cooling.HERE/"cold.py",cooling.MARSH/"fish_inputs.py"):
        files[p.name]=sha(p)
    return dict(scores=scores,source=files)
