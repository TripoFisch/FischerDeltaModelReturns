"""Run the full and thinned observation schedules against one copy of the same water."""
from pathlib import Path
import json
import math
import sqlite3
import sys

import numpy as np

from archive_cases import ARCH,HERE,read,sha
from occupied import Timed
sys.path.insert(0,str(HERE.parent/"bay_port_20261227"))
from capture import Coverage
import forecast_origin as driver
from fdmr_plugins.transport.assimilate import Assimilation,snapshot
from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_runner import assimilation as a,delta


def water_receipt(water):
    out={key:driver.array_digest(getattr(water,key))
         for key in ("flow","volume","pool_volume","opening_flow","qext")}
    for key in ("basin_volume","basin_flow"):
        out[key]=[driver.array_digest(m) for m in getattr(water,key)]
    return out


def check(state,out,budget):
    for v in [state.c,state.cn,state.cp,*state.cb,out]:
        assert np.isfinite(v).all() and np.all(v>=-1.e-8)
    scale=max(1.,sum(abs(budget.get(k,0.)) for k in ["mass_start","in","out","assimilated"]))
    frac=abs(budget["unaccounted"])/scale
    assert frac<1.e-6
    return dict(check=budget,residual=frac)


def run(base,case):
    hist,archive,receipt=read(case)
    start=driver.utc_stamp(hist["event"]["origin"])
    end=driver.utc_stamp(hist["event"]["end"])
    assert start==hist["analysis_cutoff_utc"] and end-start==336*3600
    cfg=a.settings(delta.load(base/"region"))
    main=base/"run/qual_ec.inp"
    water,src,g,first,last,initial,prep=driver.own_water(
        base/"region",base/"run",main,21,start,end=end,warmup_days=7,dsstool=base/"runtime/dsstool")
    assert len(g.channel_ids)==553 and g.dt==300
    assert water_receipt(water)==hist["water_sha256"]
    given,ge,_=a.points(cfg["stations"],g,main)
    held,he,missing=a.points(cfg["held_out"],g,main)
    a.check_apart(given,ge,held,he)
    assert not missing and [list(p) for p in held]==hist["held_points"]
    assert [list(p) for p in given]==hist["given_points"]
    issue=qd.record_of(g,start)
    every=900//g.dt
    window=int(cfg["window_h"]*3600/g.dt)
    branch=issue-window-every
    assert g.t0+issue*g.dt==start and window==300 and branch>=first
    store=driver.Readings(sqlite3.connect((base/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True))
    try:
        observed=a.observed(store,ge,g,last,through=start)
        target=a.observed(store,he,g,last)
    finally:
        store.db.close()
    assert not np.isfinite(observed[issue+1:]).any()
    times=g.t0+np.arange(last+1)*g.dt
    thin=observed.copy()
    thin[times%3600!=0,1::2]=np.nan
    _,_,before,warmup=qd.run(water,src,g,first,branch,[],start=initial)
    before_hash=driver.state_digest(before)
    _,_,free,_=qd.run(water,src,g,branch,issue,[],start=snapshot(before))
    free_hash=driver.state_digest(free)
    assert free_hash==hist["free_origin_state_sha256"],"free origin"
    meta=dict(case=case,start=start,end=end,archive=receipt,water=hist["water_sha256"],warmup=warmup,
              branch=before_hash,free_origin=free_hash,checks={})
    seen={}
    values={}
    for label in ["free","original","hours","reduced","reduced_hours"]:
        print(case,label,flush=True)
        entry=meta["checks"][label]={}
        if label=="free":
            state=snapshot(free)
        else:
            table=thin if label.startswith("reduced") else observed
            timed=label.endswith("hours")
            args=(g.net,given,table,[issue],window,10000.,cfg["error_ratio"],cfg["space"],
                  cfg["min_share"],np.log(cfg["max_factor"]))
            trial=Timed(*args,base=cfg["base"],step_s=g.dt) if timed else Assimilation(*args,base=cfg["base"])
            parity=[]
            def apply(r,tr):
                if r==issue:
                    assert driver.state_digest(tr)==free_hash
                trial(r,tr)
                if timed and r==issue:
                    prior=Coverage(*args,base=cfg["base"])
                    prior.model=trial.model.copy()
                    left=prior.innovations(r)
                    right=trial.innovations(r)
                    assert left[1]==right[1] and np.array_equal(left[0],right[0],equal_nan=True)
                    parity.append(True)
            _,_,state,b=qd.run(water,src,g,branch,issue,[],start=snapshot(before),assimilate=apply)
            assert not timed or parity==[True]
            assert trial.log[0]["record"]==issue
            entry.update(analysis=trial.log[0],earlier_gate_match=parity,window=check(state,np.array([]),b))
        origin=entry["origin_hash"]=driver.state_digest(state)
        if origin not in seen:
            records,y,final,budget=qd.run(water,src,g,issue,last,given+held,start=state,every=every)
            assert np.array_equal(times[records],archive["times"])
            assert np.array_equal(target[records],archive["observed"],equal_nan=True)
            entry["forecast"]=check(final,y,budget)
            entry["final"]=driver.state_digest(final)
            seen[origin]=label
            values[label]=y[:,len(given):].copy()
            if label in ["free","original"]:
                key="free" if label=="free" else "once_legacy_10km"
                assert np.array_equal(values[label],archive[key+"_legacy"]),"historical held"
                assert np.array_equal(y[:,:len(given)],archive[key+"_given"]),"historical given"
        else:
            prior=seen[origin]
            entry.update(reuse=prior,forecast=meta["checks"][prior]["forecast"],final=meta["checks"][prior]["final"])
            values[label]=values[prior]
        assert before_hash==driver.state_digest(before) and free_hash==driver.state_digest(free)
    assert water_receipt(water)==hist["water_sha256"]
    prefix="cadence-"+case
    np.savez_compressed(prefix+".npz",**values)
    sources=[Path(__file__),HERE/"archive_cases.py",HERE/"occupied.py",Path(driver.__file__),
             HERE.parent/"bay_port_20261227/capture.py",Path(prefix+".npz"),
             Path(sys.modules[Assimilation.__module__].__file__)]
    meta["sha256"]={p.name:sha(p) for p in sources}
    Path(prefix+".json").write_text(json.dumps(meta,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
