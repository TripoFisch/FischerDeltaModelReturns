"""Change just the future Sacramento input in a private, in-memory replay."""
import csv
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

from fdmr_plugins.dsm2 import operate
from fdmr_plugins.river_routing.calibration import running_mean
STUDY=Path(__file__).resolve().parent
sys.path[:0]=[str(STUDY.parent/k) for k in ("bay_confluence_20261227","bay_november_20261227")]
import network as n
from capture import CONTROL, Captured, HERE, driver, qd, shadow, state


def trial(base,method):
    assert method in ("verona","american","combined")
    name="inlet-"+method
    raw,geometry=n.inputs()
    source=raw["november"]
    past,means=n.history(source,CONTROL["origin"])
    lag,flags=n.times(geometry,means)
    expected=n.evaluate_start(source,CONTROL["origin"],CONTROL["end"],geometry)["panels"]["freeport"]["pred"][method]
    history=HERE.parent/"bay_clock_20261227/history.csv"
    issue=CONTROL["origin"]
    with history.open() as f:
        data={int(r["time"]):float(r["value"]) for r in csv.DictReader(f)
              if r["site"]=="11447650" and r["period"]=="november" and int(r["time"])<=issue}
    window=[data[t] for t in range(issue-99*900,issue+1,900)]
    value=running_mean(window,100)[50]
    assert np.isclose(value,np.mean(window))
    old_solver=operate.solver
    values={"method":method,"lag":lag,"extrapolated":flags,"issue":issue,"n":len(window),"mean":value}
    stamps={}

    def solve(net,run,specs,*args,**kwargs):
        assert not stamps and run.qext_names.count("sac")==1
        j=run.qext_names.index("sac")
        node=net.node_ids.index(330)
        loc=[k for k,(n,_) in enumerate(run.inflow) if n==node]
        assert len(loc)==1
        old=np.asarray(run.qext[:,j]).copy()
        future=run.t0+np.arange(len(old))*run.dt>issue
        ahead=(run.t0+np.arange(len(old))*run.dt)[future]-issue
        assert run.dt==300 and ahead[0]==run.dt and ahead[-1]==CONTROL["end"]-issue
        change=n.freeport(past,issue,np.r_[n.PRIOR,ahead],lag)[method]
        hydrograph=value+(change[100:]-np.mean(change[:100]))
        assert np.isfinite(hydrograph).all() and min(hydrograph)>=0
        np.testing.assert_allclose(n.blocks(hydrograph[2:len(expected)*300:3]),expected,atol=1e-6,rtol=0)
        delta=np.zeros_like(old)
        delta[future]=hydrograph-old[future]
        values.update(first=float(hydrograph[0]),end=float(hydrograph[-1]),blocks=expected.tolist())
        current=np.asarray(run.inflow[loc[0]][1])
        assert len(current)==len(old)-1
        run.inflow[loc[0]]=(node,(current+delta[1:]).tolist())
        run.qext[:,j]=old+delta
        mean=run.theta*delta[1:]+(1-run.theta)*delta[:-1]
        values["applied_volume_change_m3"]=float(mean.sum()*run.dt)
        stamps.update(old=old, new=old+delta)
        return old_solver(net,run,specs,*args,**kwargs)

    def collect(tf,first,net,run,e,points,pool_sizes,qual_main,tool,*,rivers,gates):
        g=shadow._solver_grid(qd.grid(tf),net,run,{r["reach"]:r["node"] for r in rivers},gates)
        assert np.array_equal(stamps["new"],run.qext[:,run.qext_names.index("sac")])
        w=state.from_solver(net,run,e,points,pool_sizes,qd.qext_pools(g))
        ix=[g.channel_ids.index(c) for c in [379,383,*range(414,422),488,489,490,491]]
        nodes={g.node_ids[k] for j in ix for k in (g.net.up[j],g.net.down[j])}
        ext=[i for i,n in enumerate(g.qext_at) if not g.qext_pool[i] and g.node_ids[n] in nodes]
        np.savez_compressed(name+".npz",t=run.t0+np.arange(w.records)*run.dt,
                            q=w.flow[:,ix],v=w.volume[:,ix],step=w.qext[:,ext],
                            ids=np.array([g.channel_ids[j] for j in ix],dtype=int),
                            xnodes=np.array([g.node_ids[g.qext_at[i]] for i in ext],dtype=int),
                            **stamps)
        values["sha256"]={p.name:driver.file_digest(p) for p in
                          (Path(__file__),HERE/"capture.py",history,Path(n.__file__),n.BUNDLE.with_suffix(".json"),Path(name+".npz"))}
        Path(name+".json").write_text(json.dumps(values,indent=2)+"\n")
        raise Captured

    run=base/"20261119T1200Z-asof"
    with patch.object(operate,"solver",solve),patch.object(shadow,"prepare",collect):
        try:
            driver.own_water(base/"region",run,run/"qual_ec.inp",21,issue,dsstool=base/"runtime/dsstool")
        except Captured:
            return
        raise RuntimeError("capture failed")


if __name__=="__main__":
    trial(Path(sys.argv[1]).resolve(),sys.argv[2])
