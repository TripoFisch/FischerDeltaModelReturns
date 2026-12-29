"""Keep the undivided historical solution while recording floodplain node levels."""
from datetime import datetime,timezone
import inspect
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.flooded import ground
import fdmr_py

import chadbourne_identify as ci
import water45
from marsh import HERE,MC,clock,package,save,sha

ROOT=Path(os.environ["ROOT"])
SOURCES=("python/fdmr_runner/shadow.py","python/fdmr_plugins/dsm2/operate.py",
    "python/fdmr_plugins/tidal_network/__init__.py","python/fdmr_plugins/flooded/ground.py",
    "crates/fdmr-py/src/lib.rs","crates/fdmr-math/src/shallow2d.rs",
    "tools/validation/assimilation/forecast_origin.py")
CASES=("aug19","nov02","oct03")
ARMS=("reed45","bank45","deep45")


def list_blocks(c):
    region=package(c)/"region"
    t=clock(c)[0]-7*86400
    day=datetime.fromtimestamp(t,timezone.utc).date()
    original=dict(ground.load(region,on=day))
    allblocks=dict(ground.load(region,tidal_pools=False,on=day))
    assert set(original).issubset(allblocks)
    labels={n:("attached" if n in original else "alternative block") for n in allblocks}
    for arm in ARMS:
        allblocks[arm]=water45.island(arm)[0]
        labels[arm]="separate physical test"
    return [(name,b,labels[name]) for name,b in allblocks.items()]


def register(c):
    assert c in CASES
    x=package(c)/"region"
    d={str(fp.relative_to(x)):sha(fp) for fp in [*(x/"ground").glob("*.json"),
            x/"ground.toml",x/"dsm2.toml",x/"tidal_pools.toml"] if fp.exists()}
    out={}
    for name,b,mode in list_blocks(c):
        out[name]=dict(use=mode,points=len(b.bed),active=int(np.isfinite(b.bed).sum()),
                  dx=b.dx,nx=b.nx,ny=b.ny,lo=np.nanmin(b.bed),hi=np.nanmax(b.bed),
                  nodes=sorted(set(u for u,*_ in b.breaches)),breaches=len(b.breaches),
                  faces=sum(len(x[1]) for x in b.breaches))
        assert not b.vegetation and b.breaches
    return dict(shapes=out,files=d,origin=clock(c)[0],start=clock(c)[0]-7*86400)


def inputs():
    old=inspect.signature(ci.operate.solver)
    exposure=dict(archive={c:register(c) for c in CASES},bindings=sha(Path(fdmr_py.__file__)),
                 sources={s:sha(ROOT/s) for s in SOURCES if (ROOT/s).is_file()},
                 default=old.parameters["flooded_scheme"].default)
    print(exposure["default"],exposure["archive"]["aug19"]["shapes"])
    save("bay-wave-sources.json",exposure)


def run(c,arm):
    assert c in CASES and arm in ("icurr","ifresh")
    receipt=json.loads((HERE/"bay-wave-sources.json").read_bytes())
    experiment=register(c)
    assert experiment==receipt["archive"][c]
    shapes=experiment["shapes"]
    ids=sorted({n for b in shapes.values() for n in b["nodes"]})
    oldsolve=ci.operate.solver
    expand=ci.runner.expand
    run=ci.operate.simulate
    start,end=clock(c)
    indices=[]
    rows={}
    proof=dict(case=c,arm=arm,nodes=ids,source=sha(HERE/"bay-wave-sources.json"))

    def recorded(net,h,specs,*args,**kwargs):
        bind=inspect.signature(oldsolve).bind(net,h,specs,*args,**kwargs)
        bind.apply_defaults()
        method=bind.arguments["flooded_scheme"]
        assert method==receipt["default"] and h.dt==300
        proof.update(active_method=method,invoked_by_option="flooded_scheme" in kwargs,
                 tolerance=bind.arguments["tolerance"])
        return oldsolve(net,h,specs,*args,**kwargs)

    def extra(net,h,*args,**kwargs):
        result=expand(net,h,*args,**kwargs)
        assert list(net.flooded_names)==[n for n,s in shapes.items() if s["use"]=="attached"]
        assert h.t0==start-7*86400 and h.t0+300*h.steps==end
        indices.extend(net.node_ids.index(v) for v in ids)
        rows.update(initial=np.asarray(h.initial[0])[indices].copy())
        proof.update(flooded=net.flooded_names,channel_count=len(net.channels),
            pools=net.pool_names,clock=[h.t0,start,end],theta=h.theta)
        return result

    def observe(op,h,specs,first,*args,**kw):
        z,q,e,pts=run(op,h,specs,first,*args,**kw)
        assert z.shape[0]==h.steps and rows["initial"].shape==(len(indices),)
        levels=np.vstack([rows["initial"],z[:,indices]])
        assert np.isfinite(levels).all()
        times=h.t0+300*np.arange(h.steps+1)
        assert times[0]==start-7*86400 and times[-1]==end
        out=MC/(c+"-bay-water.npz")
        np.savez(out,levels=levels,t=times,nodes=ids)
        proof.update(trace=sha(out),lo_m=levels.min(axis=0).tolist(),hi_m=levels.max(axis=0).tolist())
        return z,q,e,pts

    with (patch.object(ci.runner,"expand",extra),patch.object(ci.operate,"simulate",observe),
          patch.object(ci.operate,"solver",recorded),
          patch.dict(ci.ARMS,{"ifresh":(None,1.e-4)})):
        ci.full(c,arm)
    file=HERE/(c+"-"+arm+"-trace.json")
    meta=json.loads(file.read_bytes())
    assert meta["ec_peak"]==0 and meta["level_peak"]==0
    assert all(d["maximum"]==0 for d in meta["vs_standard"].values())
    proof.update(verification=sha(file),hydraulic_and_ec_identity=True)
    save(c+"-bay-water.json",proof)


if __name__=="__main__":
    if sys.argv[1]=="inputs":inputs()
    else:run(*sys.argv[1:])
