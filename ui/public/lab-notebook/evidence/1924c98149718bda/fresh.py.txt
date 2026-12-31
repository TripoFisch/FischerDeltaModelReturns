"""One private prospective forecast. Input availability and forecast delivery have distinct clocks."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import argparse
import json
import math
import sqlite3
import time

import numpy as np
from fdmr_plugins.fvcom import extend
from pilot import HISTORY, HOUR, HORIZON, require
from sweep import read,run
from east import calculate

SITES=("9414290","9415102","9415144")
RIVERS=("11447650","11303500")


def observations(db, source, site, parameter, unit, start, stop, cutoff):
    return db.execute("""SELECT t,value,fetched_at FROM obs JOIN series ON obs.series_id=series.id
        WHERE source=? AND site=? AND parameter=? AND unit=? AND t BETWEEN ? AND ?
        AND fetched_at<=? AND value IS NOT NULL ORDER BY t""",
        (source,site,parameter,unit,start,stop,cutoff)).fetchall()


def harmonic(t,series,clock):
    valid=np.isfinite(series)
    require(valid.mean()>=.85 and valid[-72:].sum()>=58,"sparse tide history")
    names=extend.resolvable(len(t),1)
    def design(times):
        return np.delete(extend.design(times,np.zeros(len(times)),names),1,axis=1)
    x=design(t)
    w,_,rank,_=np.linalg.lstsq(x[valid],series[valid],rcond=None)
    require(rank==x.shape[1],"harmonic rank")
    shift=np.nanmean((series-x@w)[-72:])
    y=design(clock)@w + shift
    return y, dict(names=list(names),coefficients=w.tolist(),prior_offset_m=float(shift))


def prepare(db, issue):
    history=issue+np.arange(-35*24,0)*HOUR
    target=issue+np.arange(1,HORIZON+1)*HOUR
    past,local,meta={},{},{}
    for site in SITES:
        rows=observations(db,"noaa-tides",site,"water_level","m",int(history[0]),issue-HOUR,issue)
        mapping={t:v for t,v,_ in rows if t%HOUR==0}
        past[site]=np.asarray([mapping.get(int(t),np.nan) for t in history])
        local[site],fit=harmonic(history,past[site],target)
        meta[site]=dict(n=len(mapping),latest=max(mapping),receipt=max(row[2] for row in rows),fit=fit)
    flows=[]
    for site in RIVERS:
        rows=observations(db,"usgs",site,"discharge","m3/s",issue-25*HOUR,issue-HOUR,issue)
        ids={t//HOUR for t,_,_ in rows}
        require(len(ids)>=20,"sparse discharge")
        q=float(np.mean([np.mean([v for t,v,_ in rows if t//HOUR==h]) for h in sorted(ids)]))
        require(np.isfinite(q) and q>0,"unsupported discharge")
        meta[site]=dict(n=len(ids),latest=max(row[0] for row in rows),
                        receipt=max(row[2] for row in rows),mean_m3_s=q)
        flows.append(q)
    require(all(v["latest"]<=issue-HOUR and v["receipt"]<=issue for v in meta.values()),"cutoff")
    pre=past[SITES[0]][-HISTORY:]
    ok=np.isfinite(pre)
    require(ok.sum()>=90 and ok[-1],"coastal initialization")
    pre=np.interp(np.arange(HISTORY),np.flatnonzero(ok),pre[ok])
    gate=local[SITES[0]]
    wave=np.r_[pre,(gate[0]+pre[-1])/2,gate]
    return meta,past,local,wave,flows


def native_levels(folder, root, issue):
    """The production grid is a separate comparison, not raw NOAA station output."""
    from fdmr_runner.native import Reach
    index=json.loads((root/"index.json").read_bytes())
    entry=next(e for e in index["reaches"] if e["id"]=="bay")
    study=Reach(root,index,entry)
    shore=read(folder,"shore")
    ll=np.column_stack([study.geometry[x] for x in ("lon","lat")])
    end=int(datetime.fromisoformat(entry["source_native_through"]).timestamp())
    start=int(datetime.fromisoformat(index["now"]).timestamp())
    require(start<=issue<end,"production timing")
    selected={}
    for site in SITES[1:]:
        lon,lat=shore[site]["lon"],shore[site]["lat"]
        distance=np.hypot((ll[:,0]-lon)*np.cos(np.deg2rad(lat)),ll[:,1]-lat)*111195
        i=int(np.argmin(distance))
        selected[site]=dict(node=i,separation_m=float(distance[i]),within_1km=bool(distance[i]<=1000),
                            values_m=[])
    for t in range(issue+HOUR,min(end,issue+HORIZON*HOUR)+1,HOUR):
        level=study.read(t).fields["level"][0]
        for d in selected.values():
            v=float(level[d["node"]])
            d["values_m"].append(v if d["within_1km"] and np.isfinite(v) else None)
    return dict(key=list(study.key),identity=entry["flow_source"],native_through=end,
                label="Published NOAA-driven mesh, coarsened and potentially adjusted",sites=selected)


def remedy(folder,case,arm):
    from pilot import network
    from sweep import integrate
    if arm=="banks":
        n,main=network(folder,"single")
        _,split=network(folder,"banks")
        main[1]=split[1]
        main.append(split[8])
        return integrate((n,main),case["wave"],case["flows"],4)
    if arm.endswith("_ramp"):
        wave=case["wave"].copy()
        wave[:25]*=(1-np.cos(np.linspace(0,np.pi,25)))/2
        return calculate(folder,dict(wave=wave,flows=case["flows"]),arm[:-5])
    if arm=="sections":
        return run(folder,case["wave"],case["flows"],arm)
    return calculate(folder,case,arm)


def forecast(folder, store, published=None):
    issued=int(time.time())//HOUR*HOUR
    with closing(sqlite3.connect(store.resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        meta,past,local,wave,flows=prepare(db,issued)
    mean=float(np.nanmean(np.load(folder/"fit-inputs.npz")["obs"][:,1]))
    case=dict(wave=wave-mean,flows=flows)
    water,failures={},{}
    for arm in ("single","pablo","main","full_pablo","sections","pablo_ramp","full_pablo_ramp","banks"):
        try:
            line,checks=remedy(folder,case,arm)
        except (ValueError,RuntimeError) as exc:
            failures[arm]=str(exc)[:180]
            continue
        frames=line[72*4+4::4]
        require(len(frames)==HORIZON,"hydraulic horizon")
        level={}
        for j,site in enumerate(SITES[1:]):
            offset=float(np.nanmean(past[site][-72:]-line[:72*4:4,j]))
            level[site]=dict(offset_m=offset,values_m=(frames[:,j]+offset).tolist())
        water[arm]=dict(checks=checks,stage_mllw=level,
                        east_strait_signed_m_s=frames[:,2].tolist(),central_signed_m_s=frames[:,3].tolist())
    require({"single","sections"}.issubset(water),"missing forecast controls")
    report=dict(excluded=failures,kind="private-research",issue=issued,cutoff=issued-HOUR,
                first=issued+HOUR,step=HOUR,hours=HORIZON,
                inputs=meta,forcing=dict(gate_relative_m=case["wave"].tolist(),reference_mean_m=mean,
                                          hours_before=HISTORY,river_m3s=flows),
                local_mllw={k:local[k].tolist() for k in SITES[1:]},
                native=water)
    if published is not None:
        report["production"]=native_levels(folder,published,issued)
    report["calculated_at"]=math.ceil(time.time())
    return report


def save(report,out):
    """Write once, then issue a separate receipt for this exact numeric file."""
    b=json.dumps(report,allow_nan=False,separators=(",",":")).encode()
    with out.open("xb") as f:
        f.write(b)
    receipt=dict(issued=report["issue"],saved_at=math.ceil(time.time()),sha256=sha256(b).hexdigest())
    with out.with_suffix(".receipt.json").open("x") as f:
        json.dump(receipt,f)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("study",type=Path)
    p.add_argument("store",type=Path)
    p.add_argument("forecast",type=Path)
    p.add_argument("--published",type=Path)
    args=p.parse_args()
    save(forecast(args.study,args.store,args.published),args.forecast)
