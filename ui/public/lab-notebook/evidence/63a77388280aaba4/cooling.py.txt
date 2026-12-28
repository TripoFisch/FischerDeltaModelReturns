"""Share the change in seasonal forcing, preserving each sensor's local level."""
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
YEAR=HERE.parent/"bay_thermal_year_20261227"
MARSH=HERE.parent/"bay_mallard_outlook_20261228"
sys.path[:0]=[str(MARSH),str(YEAR)]
import cycles
import outlook
from outlook import DAY,H,SPAN,BANDS,SITES,sha

METHODS=("hold","mean","season_last","season_mean")
TARGETS=np.arange(1,337)*H


def donor(a,t,receipt=False):
    """Retain the earlier annual fit and additionally reject invalid receipts."""
    if receipt:
        a=a[(a[:,2]>=a[:,0])&(a[:,2]<=t)]
    flag,_,coef,_=cycles.prepare(a,t,strict=receipt)
    return coef if flag["year"] else None


def adjust(a,t,donors,name,receipt=False):
    others=[v for k,v in donors.items() if k!=name and v is not None]
    if len(others)<3:
        return None
    current=outlook.fit(a,t,"water_temperature",receipt)
    if current is None:
        return None
    select=(a[:,0]%H==0)&(a[:,0]<=t)&(a[:,0]>t-25*H)
    if receipt:
        select&=(a[:,2]>=a[:,0])&(a[:,2]<=t)
    prior=a[select,0]-t
    beta=np.column_stack(others)
    levels=cycles.design(prior/DAY)@beta
    later=cycles.design(TARGETS/DAY)@beta
    return np.column_stack((current[:,:2],current[:,0]+np.median(later-levels[-1],axis=1),
                            current[:,1]+np.median(later-levels.mean(axis=0),axis=1)))


def leads(a,site,starts,donors,received):
    by_time={u:y for u,y,_ in a if u%H==0}
    used,verified,full,spaced=[],[],[],[]
    rows=[]
    support={}
    for t in starts:
        support[str(t)]={tag:[k for k,v in pool[t].items() if k!=site and v is not None]
                         for tag,pool in (("measurement",donors),("receipt",received))}
        if adjust(a,t,received[t],site,True)is not None:
            verified.append(t)
        model=adjust(a,t,donors[t],site)
        if model is None:
            continue
        check=a.copy()
        check[check[:,0]>t,1]=-1e6
        np.testing.assert_array_equal(adjust(check,t,donors[t],site),model)
        used.append(t)
        truth=np.array([by_time.get(k,np.nan)for k in t+TARGETS])
        days=np.column_stack((truth,model)).reshape(14,24,5)
        block=[(t,i+1,d[np.isfinite(d[:,0])])for i,d in enumerate(days)if np.isfinite(d[:,0]).sum()>=18]
        if len(block)==14:
            full.append(t)
            if not spaced or t-spaced[-1]>=SPAN:
                spaced.append(t)
        rows.extend(block)
    return dict(used=used,received=verified,full=full,spaced=spaced,donors=support),rows


def prepare():
    obs,info=outlook.sc.observations()
    prior=json.loads((MARSH/"outlook.json").read_bytes())
    starts=prior["scores"][SITES[0]]["water_temperature"]["support"]["complete"]
    assert len(starts)==25 and starts[-1]+SPAN==outlook.END and np.all(np.diff(starts)==DAY)
    source=cycles.read()
    groups={key:[r["site"] for r in feeds]for key,feeds in cycles.config().items()}
    donors={}
    receipts={}
    for t in starts:
        donors[t]={}
        receipts[t]={}
        for site in groups["interior"]:
            a=source[site]
            b=donor(a,t)
            donors[t][site]=b
            receipts[t][site]=donor(a,t,True)
            poison=a.copy()
            poison[poison[:,0]>t,1]=-1e6
            changed=donor(poison,t)
            if b is not None:
                np.testing.assert_array_equal(changed,b)
            else:
                assert changed is None
    for s in SITES:
        key=s+"_water_temperature"
        assert info[key]["unit"]=="degC"
        source[s]=obs[key]
    groups["marsh"]=list(SITES)
    files=[Path(__file__),MARSH/"outlook.py",MARSH/"outlook.json",YEAR/"thermometers.py",
           YEAR/"cycles.py",cycles.REPORT,cycles.DATA,cycles.CFG,outlook.sc.HERE/"rushgauge.npz",
           outlook.sc.HERE/"salt_clock.py"]
    return groups,starts,source,donors,receipts,{p.name:sha(p)for p in files}


def score(x):
    errors=x[:,1:]-x[:,[0]]
    out={"n":len(x)}
    for method,e in zip(METHODS,errors.T,strict=True):
        out[method]=dict(mae=float(abs(e).mean()),rms=float(np.mean(e**2)**.5),
                         bias=float(e.mean()),p90=float(np.quantile(abs(e),.9)))
    return out


def summarize(rows,all_leads=True):
    out={}
    for label,(lo,hi) in BANDS.items():
        if not all_leads and label not in ("all","first","second","14"):
            continue
        values=[x for _,d,x in rows if lo<=d<=hi]
        if not values:
            continue
        out[label]=dict(daily=score(np.vstack([x.mean(axis=0)for x in values])))
        if all_leads:
            out[label]["hourly"]=score(np.vstack(values))
    return out


def analyze(rows,flags,detail=True):
    result=dict(support=flags,eligible=summarize(rows,detail))
    if detail:
        result["spaced"]={str(t):summarize([r for r in rows if r[0]==t],False)for t in flags["spaced"]}
    return result


def evaluate():
    groups,starts,data,pool,received,files=prepare()
    results={}
    for s in groups["marsh"]:
        flags,rows=leads(data[s],s,starts,pool,received)
        results[s]=analyze(rows,flags)
    return dict(scores=results,starts=starts,source=files)
