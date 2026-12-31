"""Route immutable boundaries, retaining a single water trace for equal forcings."""
from __future__ import annotations

import argparse
from pathlib import Path
import pickle
import sys
import time
from unittest.mock import patch

import numpy as np

from clock_boundary import LIB, METHODS, sf
sys.path[:0]=[str(LIB/"delta_pressure_ec_20261231"),str(LIB/"delta_pressure_network_20261231")]
from ec_replay import trial
from transmit import compare_sections
from rerun import budget_identity
from timing import source
from additional import sites

BOUNDARY="b6c173c31e8177dddb3e9354ddfe8724e36a2f988e9132e4310d27276913438b"


def reference(base,k):
    lock=base/"route/forcing/boundaries.json"
    sf.require(sf.digest(lock)==BOUNDARY,"different forcing study")
    receipt=sf.read(lock)
    sf.require(receipt["code"]==sf.digest(Path(__file__).with_name("clock_boundary.py")),"forcing code")
    row=receipt["records"][k]
    file=lock.parent/(k+".npz")
    sf.require(sf.digest(file)==row["sha256"],"boundary changed")
    with np.load(file,allow_pickle=False) as src:
        return dict(src),row


def imposed(expand,levels,after,origin,applied):
    def handler(net,run,op,region,date):
        result=expand(net,run,op,region,date)
        node,prior=run.stage[0]
        sf.require(len(run.stage)==1 and not applied and len(prior)==len(levels)*3+after-1,"clock")
        changed=np.asarray(prior,float).copy()
        ticks=origin+np.arange(3*len(levels)+1)*300
        # Every previous hydraulic state through the cutoff is untouched.
        changed[after-1:]=np.interp(ticks[1:],ticks[::3],np.r_[changed[after-2],levels])
        np.testing.assert_array_equal(changed[after+1::3],levels)
        run.stage[0]=(node,changed.tolist())
        applied.append(changed)
        return result
    return handler


def sample(grid,points,water,take,locations):
    values={}
    for code,row in locations.items():
        j=grid.channel_ids.index(row["channel"])
        sf.require((grid.node_ids[grid.net.up[j]],grid.node_ids[grid.net.down[j]])==
                   (row["up"],row["down"]),"orientation")
        values[code]=sf.blend(points.z[j][take].astype(float),row["fraction"])/sf.FOOT
        if code=="SGA":
            values["flow"]=sf.interpolate(water.flow[take,j].astype(float),row["fraction"])/sf.FOOT**3
    return values


def run(base,inputs,store,case):
    sf.environment()
    boundary,record=reference(base,case)
    spec=sf.read(sf.checked(inputs,case,"-warm.json"))
    earlier=sf.read(sf.SUGAR/"hydro-lock.json")["runs"][case]
    sf.require(spec["origin"]==record["issue"]==earlier["issue"] and
               spec["end"]==record["end"]==earlier["end"],"epoch")
    folder=(store/earlier["source"]).resolve()
    target,src=source(folder,earlier["source"])
    start=spec["origin"]-300*spec["issue"]
    steps=(spec["end"]-start)//300
    first=(start-src.t0)//300
    sf.require(start==src.t0+first*300 and start+300*steps==spec["end"],"hydraulic interval")
    cache=sf.checked(inputs,case,".cache")
    sf.require(sf.digest(cache)==spec["cache"],"cache digest")
    # This is a trusted local warm state, pinned in the earlier release ledger.
    with cache.open("rb") as f:
        original=pickle.load(f)[0]
    sf.require(sf.exact_water(original)==spec["water"],"initial water")
    out=base/"route"/case
    out.mkdir(exist_ok=True)
    sf.require(not (out/"receipt.json").exists(),"route already sealed")
    after=spec["issue"]+1
    take=slice(after+2,steps+1,3)
    locations=sites()
    controls=None
    saved={}
    for arm in METHODS:
        repeated=next((tag for tag in saved if np.array_equal(boundary[arm],boundary[tag])),None)
        if repeated:
            saved[arm]=dict(saved[repeated],duplicate_of=repeated)
            continue
        print(case,arm,"routing",flush=True)
        applied=[]
        wrapper=imposed(sf.shadow.expand,boundary[arm],after,spec["origin"],applied)
        with patch.object(sf.shadow,"expand",wrapper):
            points,grid,water=sf.recover(folder,target,src,start,steps,first)
        np.testing.assert_allclose(points.z[grid.channel_ids.index(441)][1:,-1],applied[0],atol=1.e-5,rtol=0)
        integrity=budget_identity(original,water,after)
        key=sf.exact_water(water)
        values=sample(grid,points,water,take,locations)
        if arm=="tide":
            controls=water.volume[after:].copy(),water.flow[after:].copy(),list(grid.channel_ids)
        v,q,channels=controls
        sf.require(list(grid.channel_ids)==channels and len(channels)==553,"network identity")
        diff=compare_sections(v,q,water.volume[after:],water.flow[after:],channels)
        change={name:int(diff[name].sum()) for name in ("eligible","signs","signs_over_one")}
        change.update(channels=len(channels),max_volume_m3=float(diff["volume_peak_m3"].max()),
                      max_flow_m3s=float(diff["discharge_peak_m3s"].max()))
        del diff,points
        t,ec,held,state=trial(inputs,case,spec,grid,water)
        sf.require(sf.exact_water(water)==key,"transport changed hydraulics")
        sf.require(state["minimum"]>=0 and np.isfinite(ec).all(),"conductivity")
        sf.require(all(np.isfinite(x).all() and len(x)==len(t) for x in values.values()),"complete water")
        dest=out/(arm+".npz")
        if dest.exists():
            with np.load(dest,allow_pickle=False) as initial:
                resumed=dict(time=t,ec=ec,**values)
                sf.require(set(initial.files)==set(resumed) and all(np.array_equal(initial[k],v)
                           for k,v in resumed.items()),"unsealed partial changed")
        else:
            with dest.open("xb") as f:
                np.savez_compressed(f,time=t,ec=ec,**values)
        saved[arm]=dict(file=dest.name,sha256=sf.digest(dest),hydraulic=key,continuity=integrity,
                        change=change,transport=state,held=held)
        print(case,arm,"frozen",saved[arm]["sha256"][:10],flush=True)
        del grid,water,t,ec,values
    sf.require(all(x["transport"]["budget"]["mass_start"]==saved["tide"]["transport"]["budget"]["mass_start"]
                   and x["held"]==saved["tide"]["held"] for x in saved.values()),"changed initial conditions")
    sf.write(out/"receipt.json",dict(runs=saved,case=case,code=sf.digest(Path(__file__)),
             source=BOUNDARY,stations=spec["names"],cache=spec["cache"],at=int(time.time())))


def seal(base):
    root=base/"route"
    records={}
    for case in sf.CASES:
        row=sf.read(root/case/"receipt.json")
        sf.require(row["code"]==sf.digest(Path(__file__)) and row["source"]==BOUNDARY,"source")
        for name in METHODS:
            x=row["runs"][name]
            sf.require(sf.digest(root/case/x["file"])==x["sha256"],"result")
        records[case]=row
    sf.write(root/"routed.json",dict(records=records,sealed=int(time.time())))
    print(sf.digest(root/"routed.json"))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","inputs","store"):
        parser.add_argument(arg,type=Path)
    parser.add_argument("case",choices=(*sf.CASES,"seal"))
    args=parser.parse_args()
    if args.case=="seal":
        seal(args.base)
    else:
        run(**vars(args))
