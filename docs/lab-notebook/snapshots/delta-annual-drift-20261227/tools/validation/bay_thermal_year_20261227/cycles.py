"""Temperature changes from regular solar and tidal cycles, using only prior records."""
from pathlib import Path
import json
import sys
import numpy as np

from thermometers import (CFG,D,FISH,H,HERE,PREVIOUS,STORM,cases,confirm,config,sha)
sys.path.insert(0,str(PREVIOUS.parent/"bay_section_20261227"))
import thermal_phase as phase
import habitat

REPORT=HERE/"annualheat.json"
DATA=HERE/"annualheat.npz"
ANNUAL=365.2422
BASE=("mean","last","cycles")
SEASON=(*BASE,"year","season")
MEMORY=(*SEASON,"memory")


def read():
    rec=json.loads(REPORT.read_bytes())
    assert {k:tuple(v) for k,v in rec["windows"].items()}==cases()
    assert json.loads(STORM.read_bytes())["observation_store_sha256"]==rec["database"]
    for path in (CFG,FISH,STORM,DATA,HERE/"thermometers.py"):
        assert rec["inputs"][path.name]==sha(path)
    with np.load(DATA,allow_pickle=False) as arrays:
        observations=dict(arrays)
    assert confirm(observations)==rec["agreed"]
    return observations


def design(days):
    w=2*np.pi*days/ANNUAL
    return np.column_stack([np.ones(len(days)),np.cos(w),np.sin(w)])


def prepare(a,issue,strict=False):
    """Bin the last 365 complete days against each issue time, latest day first."""
    known=(a[:,0]>issue-365*D)&(a[:,0]<=issue)
    if strict:
        known&=(a[:,2]>0)&(a[:,2]<=issue)
    fit=a[known,:2]
    age=((issue-fit[:,0])//H).astype(int)
    count=np.bincount(np.unique(age)//24,minlength=365)
    day=age//24
    occupied=(count>=18)
    coverage=[int(x.sum()) for x in np.array_split(occupied,4)]
    short=fit[fit[:,0]>issue-7*D]
    covered=len(np.unique(age[age<168]))
    eligible=bool(covered>=126 and len(short) and issue-short[-1,0]<=2*H)
    flags=dict(week=eligible,hours=covered,days=int(occupied.sum()),quarters=coverage,
               year=False,memory=False)
    if not eligible or min(coverage)<45 or occupied.sum()<270:
        return flags,short,None,None
    means=np.bincount(day,weights=fit[:,1],minlength=365)/np.maximum(np.bincount(day,minlength=365),1)
    m=design(-np.arange(365)-.5)
    beta,_,rank,_=np.linalg.lstsq(m[occupied],means[occupied],rcond=None)
    assert rank==3
    flags["year"]=True
    error=means-m@beta
    ok=occupied[1:]&occupied[:-1]
    x,y=error[1:][ok],error[:-1][ok]
    flags["adjacent"]=len(x)
    rho=None
    if len(x)>=180 and x@x>0:
        rate=float((x@y)/(x@x))
        flags["daily_persistence"]=rate
        if 0<rate<1:
            flags["memory"]=True
            rho=rate
    return flags,short,beta,rho


def temperatures(feed,a,issue,targets):
    flags,prior,beta,rho=prepare(a,issue)
    if not flags["week"]:
        return {}
    t=(prior[:,0]-issue)/H
    values=prior[:,1]
    u=(targets-issue)/H
    assert np.all(u>0) and t[-1]<=0
    mean=habitat.input_mean(feed,{(feed["source"],feed["site"],feed["parameter"]):prior},issue)
    pred={"mean":np.full(len(u),mean),"last":np.full(len(u),values[-1]),
          "cycles":phase.adjusted(t,values,u)}
    if beta is None:
        return pred
    # Preserve the reading at the last actual observation, even for stale data.
    annual=design(np.r_[t[-1],u]/24)@beta
    change=annual[1:]-annual[0]
    pred["year"]=values[-1]+change
    pred["season"]=pred["cycles"]+change
    if rho is not None:
        waves=habitat.waves(t,[12.4206,24.])
        x=np.column_stack((np.ones(len(t)),t/168.,waves))
        coefficients=np.linalg.lstsq(x,values,rcond=None)[0]
        anomaly=values[-1]-annual[0]-waves[-1]@coefficients[2:]
        pred["memory"]=pred["season"]+(rho**((u-t[-1])/24)-1)*anomaly
    return pred


def flags_and_rows():
    data=read()
    flags={}
    rows=[]
    for label,(issue,end) in cases().items():
        by_area=flags[label]={}
        for group,feeds in config().items():
            checks=by_area[group]={}
            for feed in feeds:
                site=feed["site"]
                a=data[site]
                clear,_,_,_=prepare(a,issue)
                verified,_,_,_=prepare(a,issue,True)
                checks[site]=dict(measured=clear,received=verified)
                available=a[(a[:,0]>issue)&(a[:,0]<=end)]
                if not len(available) or not clear["week"]:
                    continue
                u=available[:,0]
                pred=temperatures(feed,a,issue,u)
                poison=a.copy()
                poison[poison[:,0]>issue,1]=1.e6
                replay=temperatures(feed,poison,issue,u)
                for k,y in pred.items():
                    np.testing.assert_array_equal(y,replay[k])
                    assert np.all(np.isfinite(y))
                history=a[(a[:,0]>issue-365*D)&(a[:,0]<=issue),1]
                for day in range(1,15):
                    sel=(u>issue+(day-1)*D)&(u<=issue+day*D)
                    h=len(np.unique(np.ceil((u[sel]-issue)/H)))
                    if h<18:
                        continue
                    truth=available[sel,1]
                    m={}
                    for k,v in pred.items():
                        y=v[sel]
                        m[k]=dict(**habitat.score(y,truth),daily=float(y.mean()),low=float(y.min()),
                                  high=float(y.max()),outside=int(((y<history.min())|(y>history.max())).sum()))
                    rows.append(dict(event=label,site=site,area=group,day=day,n=len(truth),hours=h,
                                     observed=float(truth.mean()),methods=m))
    return flags,rows
