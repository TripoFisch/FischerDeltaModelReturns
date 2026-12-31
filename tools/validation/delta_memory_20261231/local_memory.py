"""Station-local short-horizon EC predictions with no future measurement input."""
from collections import defaultdict
from contextlib import closing
from pathlib import Path
import argparse
import json
import zlib

import numpy as np
from fdmr_runner import contest,ledger
from arrivals import CLOCK
from launch import snapshot
from memory import tidal
from pairs import digest
from predict import DAY
from vintage import vintage
from collections import Counter

PRIOR=("hold","tide","strictTrend","agreement")
NEW=("past","memory","neighbors")
EARLIER=Path(__file__).resolve().parent.parent/"delta_arrival_20261231"/"receipt.json"
H=3600


def recent_weights(previous,t,v,issue):
    if len(t)==0 or t[-1]>issue or np.any(np.diff(t)<=0):
        raise ValueError("Invalid observation times")
    errors=[]
    launches=set()
    readings=set()
    for item in previous:
        if item["selection"]!="daily" or not issue-10*DAY<=item["issue"]<issue or item["pub"]>=issue:
            continue
        use={}
        stop=min(item["pub"]+DAY,issue)
        for i,when in enumerate(item["targets"]):
            if not item["pub"]<when<=stop:
                continue
            k=ledger._nearest(t,when)
            if k is None or not item["pub"]<t[k]<=stop:
                continue
            point=(abs(int(t[k])-when),when,i)
            use[k]=min(point,use.get(k,point))
        for k,(_,_,i) in use.items():
            errors.append([item["forecast"][s][i]-v[k] for s in PRIOR])
            readings.add(int(t[k]))
            launches.add(item["issue"])
    info=dict(issues=len(launches),distinct=len(readings),pairs=len(errors))
    if len(launches)<2 or len(readings)<24:
        return None,info
    rmse=np.sqrt(np.mean(np.square(np.asarray(errors)),axis=0))
    scale=max(.001,.1*float(np.median(rmse)))
    raw=1./(rmse+scale)**2
    return raw/raw.sum(),info


def persistence(t,residual,issue):
    if t[-1]>issue or len(t)!=len(residual):
        raise ValueError("Invalid residual set")
    known={int(epoch):float(r) for epoch,r in zip(t,residual,strict=True) if epoch>=issue-7*DAY}
    pairs=[(known[i-H],v) for i,v in known.items() if i-H in known]
    if len(pairs)<48:
        return None,len(pairs)
    prior,following=np.array(pairs).T
    denom=prior@prior
    rho=float(np.clip((following@prior)/denom,0.,1.)) if denom>0 else 0.
    return rho,len(pairs)


def analog_signal(hours,values,state,h):
    if len(hours)<2 or hours[-1]>0 or np.any(np.diff(hours)<=0):
        raise ValueError("Invalid analog inputs")
    grid=CLOCK+hours[-1]
    idx=np.searchsorted(hours,grid)
    left=hours[np.maximum(idx-1,0)]
    right=hours[np.minimum(idx,len(hours)-1)]
    valid=(grid>=hours[0])&((grid==right)|(right-left<=2.))
    tidal_signal=tidal(state,grid)
    residual=np.where(valid,np.interp(grid,hours,values)-tidal_signal,np.nan)
    if not np.isfinite(residual[-7]):
        return None,[]
    candidates=np.arange(6,len(grid)-25)
    design=np.column_stack([residual,residual-np.roll(residual,6),
                            tidal_signal,tidal_signal-np.roll(tidal_signal,6)])
    whole=np.lib.stride_tricks.sliding_window_view(np.isfinite(residual),26).all(axis=1)
    eligible=candidates[whole[candidates]&np.isfinite(design[candidates]).all(axis=1)]
    distances=np.sum((design[eligible]-design[-1])**2,axis=1)
    chosen=[]
    for k in eligible[np.argsort(distances,kind="stable")]:
        if all(abs(k-j)>=25 for j in chosen):
            chosen.append(int(k))
            if len(chosen)==5:
                break
    history=[float(grid[i]) for i in chosen]
    if len(chosen)<5:
        return None,history
    assert all(grid[i]+25<=hours[-1] for i in chosen)
    movement=np.median([residual[i:i+26]-residual[i] for i in chosen],axis=0)
    return residual[-1]+np.interp(h-hours[-1],np.arange(26),movement)+tidal(state,h),history


def bridge(h,long,estimate):
    if estimate is None:
        return long.copy()
    initial=np.clip((50-h)/25.,0.,1.)
    result=np.maximum(0.,long+initial*(estimate-long))
    assert np.isfinite(result).all()
    np.testing.assert_array_equal(result[h>=50],long[h>=50])
    return result


def generate(db,row,history):
    issue=row["issue"]
    setup=snapshot(db,row)
    state=db.execute("SELECT state FROM baseline_snapshots WHERE cycle=? AND point=? AND kind=?",
                     (issue,row["pid"],row["kind"])).fetchone()[0]
    raw=json.loads(zlib.decompress(bytes.fromhex(json.loads(state)["history_zlib_hex"])))["rows"]
    t,x=vintage(db,row,raw,Counter())
    assert x[-1]==setup["last"] and t[-1]<=issue
    fh=setup["state"]
    hours=(t-issue)/H
    h=setup["axis"]
    long=np.array(row["forecast"]["strictTrend"])
    weights,info=recent_weights(history,t,x,issue)
    past=None
    if weights is not None:
        past=weights@np.array([row["forecast"][k] for k in PRIOR])
        info["weights"]=weights.tolist()

    residual=x-tidal(fh,hours)
    level=np.median(residual[hours>=-25])
    rho,support=persistence(t,residual-level,issue)
    memory=None
    if rho is not None:
        memory=level+tidal(fh,h)+(residual[-1]-level)*rho**(h-hours[-1])
    approximation,analogs=analog_signal(hours,x,fh,h)
    info.update(available=weights is not None,lag_pairs=support,rho=rho,analog_hours=analogs)
    estimates={"past":past,"memory":memory,"neighbors":approximation}
    return {k:bridge(h,long,y).tolist() for k,y in estimates.items()},info


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("ledger","predictions","destination"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    base=json.loads(EARLIER.read_text())
    assert digest(args.predictions)==base["predictions"]
    rows=[json.loads(text) for text in args.predictions.read_text().splitlines()]
    assert len(rows)==base["records"]
    args.destination.mkdir()
    history=defaultdict(list)
    details=[]
    target=args.destination/"forecast.jsonl"
    with closing(contest._read_only(args.ledger.resolve())) as db, target.open("x") as out:
        for row in sorted(rows,key=lambda r:(r["issue"],r["selection"])):
            key=row["site"],row["param"],row["source"],row["reach"],row["kind"]
            candidates,diagnostics=generate(db,row,history[key])
            if row["selection"]=="daily":
                history[key].append(row)
            details.append(dict(site=row["site"],issue=row["issue"],selection=row["selection"],**diagnostics))
            item=dict(row,forecast={**row["forecast"],**candidates})
            out.write(json.dumps(item,allow_nan=False,separators=(",",":"))+"\n")
    proof=dict(input_sha256=base["predictions"],predictions=digest(target),rows=len(rows),details=details)
    (args.destination/"receipt.json").write_text(json.dumps(proof,indent=2,allow_nan=False)+"\n")
    print("past/memory/neighbors enabled",sum(r["available"] for r in details),sum(r["rho"] is not None for r in details),
          sum(len(r["analog_hours"])==5 for r in details))


if __name__=="__main__":
    main()
