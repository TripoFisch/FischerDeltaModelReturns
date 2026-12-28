"""Run only the changed roughness sensitivities and record their paired fields."""
import json
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.dsm2 import network
import bends

HERE=bends.HERE
sys.path.insert(0,str(HERE.parent/"bay_november_20261227"))
from capture import CONTROL, Captured, driver, qd, shadow, state

GATE=HERE.parent/"bay_gate_wave_20261227/opening-control.npz"
HEAD=HERE.parent/"bay_slough_energy_20261227/heads.npz"


def solve(base,mode):
    target=Path("curves-"+mode+".npz")
    assert not target.exists() and not target.with_suffix(".json").exists()
    read=network.read
    receipt={}

    def revise(*a,**kw):
        net,run=read(*a,**kw)
        assert not receipt
        receipt.update(bends.adjust(net,run,mode))
        print(mode,[(c,round(row["computed"]/row["n"],3))for c,row in receipt.items() if row["enabled"]])
        return net,run

    def collect(tf,first,net,run,e,points,pool_sizes,qual_main,tool,*,rivers,gates):
        g=shadow._solver_grid(qd.grid(tf),net,run,{r["reach"]:r["node"] for r in rivers},gates)
        w=state.from_solver(net,run,e,points,pool_sizes,qd.qext_pools(g))
        assert len(g.channel_ids)==553 and w.volume.min()>0 and np.isfinite(w.flow).all()
        times=run.t0+np.arange(w.records)*run.dt
        issue=CONTROL["origin"]
        sel=times>=issue
        with np.load(GATE,allow_pickle=False) as old,np.load(HEAD,allow_pickle=False) as inner:
            assert np.array_equal(times,old["t"]) and np.array_equal(times[sel],inner["t"])
            ids=list(old["ids"])+[ch for ch in inner["ids"] if ch not in old["ids"]]
            ix=[g.channel_ids.index(c) for c in ids]
            nodes=set(old["xnodes"])|set(inner["xnodes"])
            ext=[i for i,n in enumerate(g.qext_at) if not g.qext_pool[i] and g.node_ids[n] in nodes]
            xn=[int(g.node_ids[g.qext_at[i]])for i in ext]
            edges=np.array([(g.node_ids[g.net.up[i]],g.node_ids[g.net.down[i]])for i in ix],int)
            assert np.array_equal(edges[[ids.index(c)for c in inner["ids"]]],inner["edges"])
            z=np.stack([points.z[i][:,[0,-1]]for i in ix],axis=1)
            assert np.array_equal(z[0,:len(old["ids"])],old["z"][0])
            assert np.array_equal(w.volume[0,ix[:len(old["ids"])]],old["v"][0])
            assert set(xn)==nodes
            np.savez_compressed(target,t=times[sel],ids=ids,edges=edges,xnodes=xn,z=z[sel],
                                q=w.flow[sel][:,ix],v=w.volume[sel][:,ix],step=w.qext[sel][:,ext])
        files=(target,HEAD,GATE,HERE/"solve.py",Path(bends.__file__),bends.LINES,HERE/"lines.py",
               Path(driver.__file__),Path(network.__file__),HERE.parent/"bay_november_20261227/capture.py")
        report=dict(mode=mode,changes=receipt,origin=issue,first=int(times[0]),last=int(times[-1]),
                    minimum=float(w.volume.min()),hashes={p.name:bends.sha(p)for p in files})
        target.with_suffix(".json").write_text(json.dumps(report,indent=2)+"\n")
        raise Captured

    path=base/"20261119T1200Z-asof"
    with patch.object(network,"read",revise),patch.object(shadow,"prepare",collect):
        try:
            driver.own_water(base/"region",path,path/"qual_ec.inp",21,CONTROL["origin"],dsstool=base/"runtime/dsstool")
        except Captured:
            return
    raise RuntimeError("no capture")


if __name__=="__main__":
    solve(Path(sys.argv[1]).resolve(),sys.argv[2])
