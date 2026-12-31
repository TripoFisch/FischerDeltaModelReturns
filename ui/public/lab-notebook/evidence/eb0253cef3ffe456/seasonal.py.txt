"""Make six independent, observation-blind concentration replays from trusted archives."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import pickle
import sys
import time

import numpy as np

from fdmr_plugins import canal
from fdmr_plugins.dsm2 import operated_quality as oq, qual_driver as qd
from fdmr_runner import canals

HERE = Path(__file__).resolve().parent
V = HERE.parent
ROOT = V.parents[1]
REGION = ROOT/"regions/sf-bay-delta"
sys.path[:0] = [str(V/"canal_pump_views_20261231"),str(V/"delta_thermal_memory_20261230")]
from measurements import check, digest, save
from memory import read_case
from pump_archive import SITES, read
from pumps import choose, lag, sample

CASES = {"aug19":"08-19","sep03":"09-03","oct03":"10-03","oct18":"10-18",
         "nov02":"11-02","nov19":"11-19"}
NAMES = (82,217,232)
POOL = "clifton_court"
PACK = V/"bay_channels_20261229/case-inputs.json"
HEAT = V/"delta_travel_heat_20261230/audit.json"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def trusted(path, expected):
    with path.open("rb") as stream:
        check(hashlib.file_digest(stream, "sha256").hexdigest()==expected, "water archive changed")
        stream.seek(0)
        return pickle.load(stream)


def pairing(salt,thermal,key):
    """Require identical pumping and clocks. Report other differences between the water archives."""
    day = CASES[key]
    data = read(PACK)
    prefix = "hypothesis/"+key+"/"+key
    cache = data[prefix+".cache"]["sha256"]
    expected = data[prefix+"-warm.json"]["sha256"]
    info = salt/key/(key+"-warm.json")
    check(sha(info)==expected,"changed restart record")
    m = read(info)
    check(m["cache"]==cache and "HBP" not in str(m["names"]).upper(),"unexpected warmup")
    salt_state = trusted(salt/key/(key+".cache"), cache)
    w,_,g,i,last,_,clock,given,held = salt_state[:9]
    check("HBP" not in str(given+held).upper(),"local salt target")
    history = read(HEAT)["eligible"][day]
    folder = thermal if day=="11-19" else thermal/day
    check(sha(folder/"network.pickle")==history["water"],"changed heat archive")
    heat_state = read_case(thermal,day)
    _,water,cfg,inputs,tg,tw,_,tc = heat_state
    check("HBP" not in str(cfg).upper() and "HBP" not in str(inputs).upper(),"local thermal input")
    check(0<i<last and i%3==last%3==0 and clock[i]==m["origin"]==history["issue"]==
          inputs["issue"] and clock[last]==m["end"],"different issue")
    check(m["end"]<=m["origin"]+336*3600 and w.dt==tw.dt==300,"clock support")
    np.testing.assert_array_equal(clock,tc)
    for k in ("qext_names","channel_ids","node_ids","qext_at","qext_pool"):
        check(list(getattr(g,k))==list(getattr(tg,k)),"different grid "+k)
    swp = g.qext_names.index("swp")
    np.testing.assert_array_equal(w.qext[:,swp],tw.qext[:,swp])
    pool = g.pool_names.index(POOL)
    check(pool==tg.pool_names.index(POOL),"Clifton Court position")
    check(set(g.pool_names)<=set(tg.pool_names) and
          set(tg.pool_names)-set(g.pool_names)<={"mccormack_williamson"}, "other pools")
    def largest(x,y):
        return float(np.max(np.abs(x.astype(float)-y.astype(float))))
    fields=("qext","volume","pool_volume","opening_flow","flow")
    comparison=dict(identical=all(np.array_equal(getattr(w,k),getattr(tw,k)) for k in fields),
                    other_thermal_pools=sorted(set(tg.pool_names)-set(g.pool_names)),
                    all_external_max_m3_s=largest(w.qext,tw.qext),banks_export_max_m3_s=0.,
                    clifton_max_m3=largest(w.pool_volume[:,pool],tw.pool_volume[:,pool]))
    for grid in (g,tg):
        pool = grid.pool_names.index(POOL)
        swp = grid.qext_names.index("swp")
        check(grid.qext_pool[swp] and grid.qext_at[swp]==pool, "wrong pump")
        joints = [node for q,node in zip(grid.net.open_pool,grid.net.open_node,strict=True) if q==pool]
        check([grid.node_ids[j] for j in joints]==[72],"changed intake junction")
        names = tuple(k for k,a,b in zip(grid.channel_ids,grid.net.up,grid.net.down,strict=True)
                      if a in joints or b in joints)
        check(names==NAMES,"different channel donors")
    source = dict(salt=cache,heat=water,forcing=sha(folder/"wired"/oq.INPUT),
                  issue=int(clock[i]),end=int(clock[last]),channels=NAMES,pool=POOL,water=comparison)
    return salt_state,heat_state,source


def chemistry(state):
    w,src,g,i,last,tr,clock = state[:7]
    pool = g.pool_names.index(POOL)
    ids = [g.channel_ids.index(k) for k in NAMES]
    results = np.empty((1+(last-i)//3,2))
    done = np.zeros(len(results),bool)

    def collect(r,block,*_):
        if (r-i)%3:
            return
        n=(r-i)//3
        check(0<=n<len(results) and not done[n],"duplicate record")
        mass=np.bincount(g.net.channel_of, block.v*block.c)
        volume=np.bincount(g.net.channel_of, block.v)
        check(np.all(volume[ids]>0.) and block.vp[pool]>0., "dry source")
        results[n]=[(mass[ids]/volume[ids]).mean(), block.cp[pool]]
        done[n]=True

    collect(i,tr)
    _,_,_,balance=qd.run(w,src,g,i,last,[],every=last+1,start=tr,tally=collect)
    relative=abs(balance["unaccounted"])/max(abs(balance["mass_start"])+abs(balance["in"]),1.)
    check(relative<1e-7 and done.all() and np.isfinite(results).all(),"EC budget or coverage")
    return results,float(relative)


def thermal(state,ix):
    _,_,cfg,inputs,g,w,sections,clock=state
    forcing=oq.forcing(inputs,cfg,"temperature",g,clock)
    fields,budget=oq.carry("temperature",g,w,clock[::3],sections,forcing,first=1)
    ids=[g.channel_ids.index(k) for k in NAMES]
    pool = g.pool_names.index(POOL)
    values=np.column_stack((fields.channels[ix][:,ids].astype(float).mean(axis=1),
                            fields.pools[ix,pool]))
    check(np.isfinite(values).all() and budget["relative_error"]<1e-7,"temperature coverage")
    return values,float(budget["relative_error"])


def routes():
    geometry,members,areas=canal.geometry(canals.load(REGION),read(REGION/"canals.json"))
    cells=next(p for inlet,p in zip(geometry["inlets"],members,strict=True) if inlet["export"]=="swp")
    volume=areas[cells]*[geometry["elements"][i]["end_m"] for i in cells]
    capacity=volume.cumsum()-.5*volume
    rows=choose(geometry,cells,SITES["HBP"][:2])
    check([geometry["elements"][i]["id"] for _,i in rows]==[6,7],"different routing")
    return [(geometry["elements"][k]["id"],d,float(capacity[cells.index(k)])) for d,k in rows]


def predict(salt,heat,key,out):
    dest=out/(key+".npz")
    stamp=out/(key+".json")
    check(not dest.exists() and not stamp.exists(),"refuse overwrite")
    salt_state,heat_state,source=pairing(salt,heat,key)
    w,_,g,i,last,_,clock=salt_state[:7]
    ix=np.arange(i,last+1,3)
    times=clock[ix]
    check(np.all(np.diff(times)==900) and times[0]%3600==0,"irregular clock")
    q=-w.qext[ix,g.qext_names.index("swp")].astype(float)
    check(np.isfinite(q).all() and (q>=0.).all(),"invalid pumping")
    hourly=times[4::4]
    data=dict(hourly=hourly,times=times,q=q)
    ec,e_budget=chemistry(salt_state)
    temp,t_budget=thermal(heat_state,ix//3)
    points=[]
    for k,d,vol in routes():
        left=lag(times,q,vol,hourly)
        known=np.isfinite(left)
        for label,values in (("ec",ec),("temperature",temp)):
            for arm,column in (("channels",0),("pool",1)):
                estimates=sample(times,left,values[:,column])
                np.testing.assert_array_equal(np.isfinite(estimates),known)
                data[f"s{k}_{label}_{arm}"]=estimates
        data[f"s{k}_departure"]=left
        hours=(hourly[known]-left[known])/3600
        points.append(dict(segment=k,offset_m=d,volume_m3=vol,valid=int(known.sum()),
                      hours=len(known),lag_h=[float(hours.min()),float(hours.max())] if len(hours) else None))
    with dest.open("xb") as f:
        np.savez_compressed(f,**data)
    proof=dict(source=source,key=key,points=points,ec_budget=e_budget,temperature_budget=t_budget,
               export_m3_s=[float(q.min()),float(q.max())],arrays=sha(dest),code=sha(Path(__file__)))
    save(stamp,proof)
    print(key,proof["export_m3_s"],[v["valid"] for v in points],e_budget,t_budget,flush=True)


def lock(out):
    cases={}
    for key in CASES:
        proof=read(out/(key+".json"))
        check(proof["key"]==key and proof["code"]==sha(Path(__file__)) and
              proof["arrays"]==sha(out/(key+".npz")),"changed series")
        cases[key]=proof
    record=dict(cases=cases,locked_at=int(np.ceil(time.time())),model_inputs=sha(PACK),
                heat_inputs=sha(HEAT),prior_forecast=sha(V/"canal_pump_views_20261231/pump-lock.json"))
    save(out/"sealed.json",record)
    print(digest((out/"sealed.json").read_bytes()))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case",choices=(*CASES,"lock"))
    for name in ("salt","heat","out"):
        ap.add_argument(name,type=Path)
    opts=ap.parse_args()
    if opts.case=="lock":
        lock(opts.out)
    else:
        predict(opts.salt,opts.heat,opts.case,opts.out)
