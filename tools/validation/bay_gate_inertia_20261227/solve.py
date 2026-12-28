"""Preserve recent open flow through the apparent slack at initialization."""
import json
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.dsm2 import operate

HERE = Path(__file__).resolve().parent
NOV = HERE.parent/"bay_november_20261227"
sys.path[:0] = [str(NOV),str(HERE.parent/"bay_cross_channel_20261227")]
import clock_rule as clock
from capture import CONTROL, Captured, driver, qd, shadow, state

EXTRA = [365,366,423,417,430,51]
MODES = ("continuous","expire")


def simulate(root, mode):
    assert mode in MODES
    details,a,history,_,_ = clock.sources()
    rule = details["rule"]
    issue,end = details["origin"],details["end"]
    assert issue==CONTROL["origin"] and end==CONTROL["end"]
    estimate=clock.estimate(a[a[:,0]<=issue],issue,rule,receipt=False)
    assert estimate==(False,True)
    high=a[(a[:,0]<=issue)&(abs(a[:,1])>=rule["open_above"]),0]
    assert len(high)>=2 and high[-1]-high[-2]<=8*clock.H and issue-high[-1]<8*clock.H
    last=int(high[-1])
    cutoff=(issue if mode=="continuous" else last)+rule["max_gap_h"]*clock.H
    stem=Path("inertia-"+mode+".npz")
    assert not stem.exists() and not stem.with_suffix(".json").exists()
    series=operate.series_on_steps
    verified={}

    def revise(row,times,tool,*args,**kwargs):
        values=series(row,times,tool,*args,**kwargs)
        if row[0]!=details["series"][0]:
            return values
        assert not verified and row[3]==details["series"][3]
        ix=np.searchsorted(times,history[:,0])
        assert np.array_equal(times[ix],history[:,0])
        assert np.array_equal(values[ix],history[:,1])
        assert np.all(values[(times>issue)&(times<=end)]==rule["closed"])
        revised=values.copy()
        revised[(times>last)&(times<=cutoff)]=rule["open"]
        assert np.array_equal(values[times<=last],revised[times<=last])
        verified.update(t=times[ix],position=revised[ix],original=values[ix])
        return revised

    def collect(tf,first,net,run,e,points,pool_sizes,qual_main,tool,*,rivers,gates):
        base=qd.grid(tf)
        g=shadow._solver_grid(base,net,run,{r["reach"]:r["node"] for r in rivers},gates)
        w=state.from_solver(net,run,e,points,pool_sizes,qd.qext_pools(g))
        previous=NOV/"water.npz"
        earlier=HERE.parent/"bay_fork_water_20261227/forkcase-original.npz"
        with np.load(previous,allow_pickle=False) as old, np.load(earlier,allow_pickle=False) as level:
            times=run.t0+np.arange(w.records)*run.dt
            assert np.array_equal(times,old["t"]) and np.array_equal(level["t"],times)
            assert np.array_equal(verified["t"],times[-len(verified["t"]):])
            ids=list(old["ids"])+EXTRA
            ix=[g.channel_ids.index(c) for c in ids]
            prior=ix[:len(old["ids"])]
            nodes={g.node_ids[k] for j in prior for k in (g.net.up[j],g.net.down[j])}
            ext=[i for i,n in enumerate(g.qext_at) if not g.qext_pool[i] and g.node_ids[n] in nodes]
            xnodes=[g.node_ids[g.qext_at[i]] for i in ext]
            assert np.array_equal(xnodes,old["xnodes"])
            compare=times<=last
            for k,v in [("q",w.flow[:,prior]),("v",w.volume[:,prior]),("step",w.qext[:,ext])]:
                assert np.array_equal(v[compare],old[k][compare]),k
            z=np.stack([points.z[j][:,[0,-1]] for j in ix],axis=1)
            assert np.array_equal(z[:,[ids.index(i)for i in level["ids"]]][compare],level["level"][compare])
            assert np.min(w.volume[:,ix])>0
            np.savez_compressed(stem,t=times,position=verified["position"],position_t=verified["t"],
                     xnodes=xnodes,ids=ids,q=w.flow[:,ix],v=w.volume[:,ix],step=w.qext[:,ext],z=z)
        keep=[Path(__file__),Path(clock.__file__),clock.FILE,stem,previous,earlier,Path(operate.__file__),Path(driver.__file__)]
        report=dict(mode=mode,last=last,issue=issue,end=end,cutoff=cutoff,estimate=estimate,
                    verified=int(compare.sum()),origin_samples=int((times<=issue).sum()),
                    digest={p.name:clock.sha(p) for p in keep})
        stem.with_suffix(".json").write_text(json.dumps(report,indent=2)+"\n")
        raise Captured

    path=root/"20261119T1200Z-asof"
    with patch.object(operate,"series_on_steps",revise),patch.object(shadow,"prepare",collect):
        try:
            driver.own_water(root/"region",path,path/"qual_ec.inp",21,issue,dsstool=root/"runtime/dsstool")
        except Captured:
            return
        raise RuntimeError("capture failed")


if __name__=="__main__":
    simulate(Path(sys.argv[1]).resolve(),sys.argv[2])
