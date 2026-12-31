"""Replace Liberty storage area only and measure each reversible exchange."""
from functools import partial
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np

from control import DAYS,digest
from native_replay import volume
from overflow import integrate
from section_run import modified
import island_mesh
import island_run


HERE = Path(__file__).resolve().parent
SECTIONS = HERE.parent/"ryer_sections_20261231"
SURFACE = HERE.parent/"liberty_surface_20261231"/"partition.json"
SOURCE = "aba3dabf28dedea94823a44f010c3870423a931dcf3c218bb7e6ae4eb5faa7fd"
PARTS = ("third","depth","distance")
METHODS = ("redistribute","combined","coupled")
VARIANTS = ("distributed","equivalent")
POOLS = ("liberty","liberty_north")
OLD = island_mesh.redistribute
AUDIT = island_run.budget


def read(path):
    return json.loads(path.read_bytes())


def split(net,run,*args,part):
    assert digest(SURFACE)==SOURCE and part in PARTS
    record = read(SURFACE)
    curve = record["curves"][part]
    assert record["adequate"] and curve["accepted"]
    j = net.pool_names.index("liberty")
    native = net.pools[j][0]
    assert np.array_equal(native,record["native_table"])
    stage = run.initial[2][j][0]
    OLD(net,run,*args)
    pool = [net.pool_names.index(k) for k in POOLS]
    assert pool[0]==j
    # The original opening conductance is based on the one-third geometry.
    # Change the storage curve only, including no change to the initial stage.
    for i,key in zip(pool,("south","north"),strict=True):
        profile,arms,index = net.pools[i]
        assert run.initial[2][i][0]==stage
        assert len(arms)==2 and index<0
        z,a = curve[key]
        assert min(a)>0. and min(np.diff(z))>0. and min(np.diff(a))>=0.
        net.pools[i] = (z,a),arms,index
    levels = np.unique(np.r_[native[0],curve["south"][0],stage])
    both = [net.pools[i][0] for i in pool]
    np.testing.assert_allclose(sum(np.interp(levels,*p) for p in both),
                               np.interp(levels,*native),rtol=1.e-12)
    np.testing.assert_allclose(sum(volume(p,levels) for p in both),
                               volume(native,levels),rtol=1.e-12,atol=1.e-8)


def flux(net,run,w,p,e,z,sizes,mode,part,variant):
    report = AUDIT(net,run,w,p,e,z,sizes,mode)
    proof = dict(partition=part,variant=variant,source=SOURCE)
    for name in POOLS:
        j = net.pool_names.index(name)
        size = sizes[j]
        table,openings,idx = net.pools[j]
        assert size==3 and len(openings)==2 and idx<0
        start = sum(a+1 for a in sizes[:j])
        records = np.vstack([run.initial[2][j],e[:,start:start+size]])
        levels = records[:,0]
        water = volume(table,levels)
        flows = integrate(records[:,1:],run,p.flow_parts,start)
        exchange = []
        for i,(_,a,b,_,_) in enumerate(openings):
            dq = run.dt*flows[:,i]
            exchange.append(dict(inward_m3=float(np.maximum(dq,0.).sum()),
                                 outward_m3=float(np.maximum(-dq,0.).sum()),
                                 peak_inward_m3s=float(flows[:,i].max()),
                                 peak_outward_m3s=float(-flows[:,i].min()),
                                 coefficient_in=a,coefficient_out=b))
        net_m3 = float((run.dt*flows).sum())
        proof[name] = dict(initial_m=float(levels[0]),low_m=float(levels.min()),
                           high_m=float(levels.max()),start_m3=float(water[0]),
                           end_m3=float(water[-1]),net_in_m3=net_m3,
                           residual_m3=float(water[-1]-water[0]-net_m3),
                           external=exchange[0],transfer=exchange[1])
    return dict(**report,storage=proof)


def run(base,reference,out,part,variant,tasks):
    assert part in PARTS and variant in VARIANTS
    directory = out/(part+"-"+variant)
    directory.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (patch.object(island_mesh,"across",partial(modified,variant=variant)),
          patch.object(island_mesh,"redistribute",partial(split,part=part)),
          patch.object(island_run,"budget",partial(flux,part=part,variant=variant))):
        for task in tasks:
            day,method = task.split(":")
            assert day in DAYS and method in METHODS
            island_run.run_trial(base,reference,directory,day,method)


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:4]),*sys.argv[4:6],sys.argv[6:])
