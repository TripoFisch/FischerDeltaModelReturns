"""Two causal indicators of slack tide. No changes to model forcing."""
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys
import json
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_cross_channel_20261227"))
import clock_rule as c

H,D=c.H,c.D
NAMES=("observed_rule","through_slack","lunar_day","weekly")
M2,K1=12.4206,23.9345


def lunar_day(past):
    when=past[-1,0]-2*M2*H+np.arange(9)*H
    i=np.searchsorted(past[:,0],when)
    if np.any(i==0) or np.any(i>=len(past)) or np.any(past[i,0]-past[i-1,0]>H):
        return None
    return np.interp(when,past[:,0],past[:,1])


def design(hours):
    return np.column_stack([np.ones(len(hours)),hours/24,
                            np.sin(hours*2*np.pi/M2),np.cos(hours*2*np.pi/M2),
                            np.sin(hours*2*np.pi/K1),np.cos(hours*2*np.pi/K1)])


def weekly(past):
    time=(past[:,0]-past[-1,0])/H
    if np.ptp(time)<144 or len(np.unique(np.ceil(time)))<.90*168:
        return None
    coeff,_,rank,_=np.linalg.lstsq(design(time),past[:,1],rcond=None)
    if rank!=6:
        return None
    return design(np.arange(9))@coeff


def predict(a,t,rule,receipt):
    state=c.estimate(a,t,rule,receipt=receipt)
    if state is None:
        return None
    control,extended=state
    if control or not extended:
        return (*state,control,control),[False,False]
    i,j=np.searchsorted(a[:,0],[t-7*D,t],side="right")
    past=a[i:j]
    if receipt:
        past=past[(past[:,2]>=past[:,0])&(past[:,2]<=t)]
    supported=[]
    kept=[]
    for fit in (lunar_day,weekly):
        trace=fit(past)
        supported.append(trace is not None)
        big=abs(trace)>=rule["open_above"] if trace is not None else None
        kept.append(bool(big is not None and not big[0] and big[1:].sum()>=2))
    return (*state,*kept),supported


def metrics(rows):
    out=c.errors(rows)
    for k,name in enumerate(NAMES[2:],2):
        shut=sum(int(not state[k] and ref)for state,ref in rows)
        wrong=sum(int(state[k] and not ref)for state,ref in rows)
        out[name]=dict(false_open=wrong,false_shut=shut,wrong=shut+wrong)
    return out


def study(a,info,receipt):
    end,issue,rule=info["end"],info["origin"],info["rule"]
    rows,changed=[],[]
    months=defaultdict(list)
    support=np.zeros(2,dtype=int)
    storm=None
    for t in range(1775026800+2*D,end-8*H+1,H):
        p=predict(a,t,rule,receipt)
        if p is None:
            continue
        states,eligible=p
        truth=c.evidence(a,t,rule)
        if t==issue:
            storm=dict(states=states,supported=eligible,activity=truth)
        if truth is None:
            continue
        row=(states,truth)
        support+=eligible
        if states[0]!=states[1]:
            changed.append(dict(t=t,state=states,eligible=eligible,truth=truth))
        rows.append(row)
        months[datetime.fromtimestamp(t,timezone.utc).month].append(row)
    return dict(all=metrics(rows),support=support.tolist(),issue=storm,changes=changed,
                months={str(m):metrics(r) for m,r in months.items()})


def evaluate():
    info,a,*_=c.sources()
    earlier=c.HERE/"prospective.json"
    old=json.loads(earlier.read_bytes())["records"]
    results={}
    for name,receipt in (("measured",False),("received",True)):
        group=study(a,info,receipt)
        for key,value in old[name]["all"].items():
            assert group["all"][key]==value
        for m,values in old[name]["months"].items():
            for key,value in values.items():
                assert group["months"][m][key]==value
        results[name]=group
    assert results["measured"]["all"]["n"]==3011
    files=(Path(__file__),Path(c.__file__),Path(c.gates.__file__),c.FILE,c.FILE.with_suffix(".json"),earlier)
    return dict(records=results,hashes={p.name:c.sha(p) for p in files})
