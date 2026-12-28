"""Background heating on a partial year with no future weather observations."""
from datetime import datetime,timezone
from pathlib import Path
import sys
import tomllib
import numpy as np
from fdmr_plugins.river_routing import heat

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_marsh_cooling_20261228"))
import cooling
from cooling import prepare,cycles,DAY,H,sha
from outlook import BANDS as BANDS

START=int(datetime(2026,7,1,8,tzinfo=timezone.utc).timestamp())
LAST=int(datetime(2026,11,19,8,tzinfo=timezone.utc).timestamp())
ISSUES=np.arange(START,LAST+1,DAY,dtype=np.int64)
TAU=(0,7,14,28,56,112)
METHODS=("hold","mean","cycles","annual","solar")
DAY0=START-910*DAY
HOURS=np.arange(1,337)


def solar():
    cfg=tomllib.loads(cycles.CFG.read_text("utf8"))["temperature"]["scalars"]
    t=np.arange(DAY0+H//2,LAST+15*DAY,H,dtype=np.int64)
    values=heat.sunlight(t,cfg["lat"],-cfg["long"],cfg["elev"]*.3048,np.zeros(len(t)))
    days=values.reshape(-1,24).mean(axis=1)
    forcing=np.tile(days[:,None],(1,len(TAU)))
    for j,lag in enumerate(TAU[1:],1):
        mem=np.exp(-1/lag)
        for i in range(1,len(days)):
            forcing[i,j]=days[i]+mem*(forcing[i-1,j]-days[i])
    return forcing


def response(x,y):
    """Least squares with one intercept and a nonnegative gain."""
    dx=x-x.mean(axis=0)
    dy=y-y.mean()
    den=(dx*dx).sum(axis=0)
    num=dx.T@dy
    gain=np.maximum(0.,np.divide(num,den,out=np.zeros_like(num),where=den>0))
    cost=np.sum((dy[:,None]-dx*gain)**2,axis=0)
    j=int(cost.argmin())
    return j,float(gain[j])


def historical(a,t,receipt):
    valid=(a[:,0]<=t)&(a[:,0]>t-180*DAY)
    if receipt:
        valid&=(a[:,2]>=a[:,0])&(a[:,2]<=t)
    b=a[valid]
    idx=179-((t-b[:,0])//DAY).astype(int)
    n=np.bincount(idx,minlength=180)
    keep=n>=18
    if keep.sum()<135 or keep.reshape(4,45).sum(axis=1).min()<30:
        return None
    v=np.bincount(idx,weights=b[:,1],minlength=180)/np.maximum(n,1)
    return keep,v[keep]


def coefficients(a,t,sun):
    prior=historical(a,t,False)
    if prior is None:
        return None
    keep,y=prior
    i=int((t-DAY0)//DAY)
    days=np.arange(-180,0)+.5
    model=cycles.design(days[keep])
    beta,_,rank,_=np.linalg.lstsq(model,y,rcond=None)
    assert rank==3
    j,gain=response(sun[i-180:i][keep],y)
    # Include one midpoint before the observation window and one after day 14.
    x=np.arange(-2,337)/24
    smooth=np.interp(x,np.arange(-1,15)+.5,sun[i-1:i+15,j])*gain
    return dict(n=int(len(y)),tau=TAU[j],gain=gain,beta=beta.tolist()),np.vstack((cycles.design(x)@beta,smooth))


def shared(name,donors,age):
    others=[v[1]for s,v in donors.items()if s!=name and v is not None]
    if len(others)<3:
        return None
    values=np.stack(others)
    return np.median(values[:,:,3:]-values[:,:,[2-age]],axis=0)


def history(a,t,strict=False):
    b=a[(a[:,0]<=t)&(a[:,0]>t-7*DAY)]
    if strict:
        b=b[(b[:,2]>=b[:,0])&(b[:,2]<=t)]
    recent=b[b[:,0]>t-25*H,1]
    if len(b)<126 or t-b[-1,0]>2*H or len(recent)<23:
        return None
    return b,float(recent.mean())


def predict(a,t,site,pool):
    inputs=history(a,t)
    if inputs is None:
        return None
    b,mean=inputs
    age=int((t-b[-1,0])//H)
    delta=shared(site,pool,age)
    if delta is None:
        return None
    wave=cycles.phase.adjusted((b[:,0]-t)/H,b[:,1],HOURS)
    return np.column_stack((np.full(336,b[-1,1]),np.full(336,mean),wave,wave+delta[0],wave+delta[1]))


def generate():
    groups,_,source,_,_,files=prepare()
    data={s:a[a[:,0]%H==0]for s,a in source.items()}
    lookup={s:dict(a[:,:2])for s,a in data.items()}
    donors=groups["interior"]
    sun=solar()
    records={s:[]for s in data}
    support={s:dict(used=[],received=[],incomplete=0,missing_target_history=0,too_few_donors=0)for s in data}
    drivers={}
    for index,u in enumerate(ISSUES):
        t=int(u)
        pool={s:coefficients(data[s],t,sun)for s in donors}
        received={s for s in donors if historical(data[s],t,True)is not None}
        drivers[str(t)]={s:v[0] if v is not None else None for s,v in pool.items()}
        if index%14==0:
            for s in donors:
                a=data[s].copy()
                a[a[:,0]>t,1]=1.e6
                test=coefficients(a,t,sun)
                if pool[s] is None:
                    assert test is None
                else:
                    np.testing.assert_array_equal(pool[s][1],test[1])
        for s,a in data.items():
            coverage=support[s]
            if len(received-{s})>=3 and history(a,t,True)is not None:
                coverage["received"].append(t)
            pred=predict(a,t,s,pool)
            if pred is None:
                coverage["missing_target_history" if history(a,t)is None else "too_few_donors"]+=1
                continue
            coverage["used"].append(t)
            if index%14==0:
                poisoned=a.copy()
                poisoned[poisoned[:,0]>t,1]=1.e6
                np.testing.assert_array_equal(pred,predict(poisoned,t,s,pool))
            y=np.array([lookup[s].get(k,np.nan)for k in t+HOURS*H])
            err=(pred-y[:,None]).reshape(14,24,5)
            for day,block in enumerate(err,1):
                x=block[np.isfinite(block[:,0])]
                if len(x)<18:
                    coverage["incomplete"]+=1
                    continue
                assert np.isfinite(x).all()
                records[s].append((index,day,x))
    for p in (Path(__file__),Path(heat.__file__),Path(cycles.phase.__file__),Path(cooling.__file__)):
        files[p.name]=sha(p)
    return groups,records,support,drivers,files
