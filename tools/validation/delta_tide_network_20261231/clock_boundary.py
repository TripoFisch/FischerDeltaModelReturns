"""Generate all four boundary versions before solving any network challenge."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

import numpy as np

HERE=Path(__file__).resolve().parent
LIB=HERE.parent if (HERE.parent/"delta_tide_endpoint_20261231").is_dir() else Path.cwd()/"tools/validation"
sys.path.insert(0,str(LIB/"delta_tide_tail_20261231"))
from clock_tail_math import FIELDS, STEP, Station, WEEK, delta, sf, supported_shift
from clock_edge_math import METHODS, candidates, check
from hindcast_data import archive, cases, panel


def make(field,astro,t,end,stored):
    start=t-WEEK*STEP
    n=(end-start)//STEP+1
    source=Station(field,astro,t)
    control,_=delta.carried_on(source,FIELDS,start,n,t,False)
    reference=np.array(control[WEEK+1:],dtype=float)
    site=Station(field,astro,t)
    g=delta.grid(site,FIELDS,start,n,cutoff=t)
    p=site.values(delta.noaa_tides.SOURCE,"9415102",delta.TIDE,start-86400,start+(n+1)*STEP)
    sf.require(source.calls==site.calls and g[WEEK] is not None,"actual query and measured cutoff")
    pred=delta.on_grid([(v.t,v.value) for v in p],start,STEP,n)
    y=np.asarray(g[:WEEK+1],dtype=float)
    wave=np.asarray(pred[:WEEK+1],dtype=float)
    old=delta.fit_tide(g[:WEEK+1],pred[:WEEK+1],STEP)
    sf.require(old is not None,"no original fit")
    setup=candidates(y,wave,old,"CDEC:MRZ","9415102")
    supported=end+STEP in stored and end+STEP in astro and abs(stored[end+STEP]-astro[end+STEP])<=1.e-6
    fields,settings={},{}
    for name,coeff in setup.items():
        lag,gain,offset=coeff
        switched=coeff is not old
        reason="reference"
        if switched:
            sf.require(old[0]==0. and 0.<abs(lag)<.5,"guard")
            reason="endpoint"
            if lag < 0. and not supported:
                reason="neighbor unavailable"
                lag,gain,offset=old
                switched=False
        if switched:
            tide=supported_shift(pred,p,start,STEP,lag)
            sf.require(tide[-1] is not None,"unmatched neighbor")
            forecast=[None if v is None else gain*v+offset for v in tide]
            filled,_=delta.extend(g,forecast,WEEK,n,delta.BLEND)
            result=np.asarray(filled[WEEK+1:],dtype=float)
        else:
            result=reference
        if old[0]!=0.:
            sf.require(result is reference,"changed resolved forecast")
        fields[name]=result
        settings[name]=dict(shift=lag*STEP/60,scale=gain,offset=offset,changed=switched,reason=reason,
                           max_change_cm=float(np.max(np.abs(result-reference))*100))
    sf.require(set(fields)==set(METHODS),"arms")
    return fields,settings,supported


def freeze(base,folder,store):
    sf.environment()
    check()
    (water,_,astro),source=panel(store,folder/"noaa","MRZ")
    _,stored,_=archive(store)
    dest=base/"route/forcing"
    dest.mkdir(parents=True)
    records={}
    for key,t,end in cases():
        if key not in sf.CASES:
            continue
        fields,stats,has=make(water,astro,t,end,stored)
        output=dest/(key+".npz")
        with output.open("xb") as stream:
            np.savez_compressed(stream,**fields)
        rec=dict(issue=t,end=end,settings=stats,next_tick_overlap=has,sha256=sf.digest(output))
        records[key]=rec
        print(key,*(round(v["shift"],3) for v in stats.values()),has)
    sf.require(set(records)==set(sf.CASES),"missing boundary")
    sf.write(dest/"boundaries.json",dict(records=records,source=source,sealed=int(time.time()),
             code=sf.digest(Path(__file__))))
    print(sf.digest(dest/"boundaries.json"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("base","folder","store"):
        p.add_argument(key,type=Path)
    freeze(**vars(p.parse_args()))
