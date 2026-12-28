"""Run identical seasonal hydraulics and retain salt trials only for changed water."""
from pathlib import Path
from unittest.mock import patch
import sys
import json
import numpy as np
import h5py
from fdmr_plugins.dsm2 import network

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path[:0]=[str(BASE/"bay_slough_bends_20261227"),str(BASE/"bay_november_20261227")]
import bends
from capture import driver, qd, shadow, state, Captured, FT, CFS

IDS=[379,383,*range(414,422),365,366,423,378,380,381,382,388]


def trial(base,case,mode):
    archive=BASE/"bay_seasons_20261227"/(case+".json")
    history=json.loads(archive.read_bytes())
    issue,end=history["origin"],history["end"]
    assert end-issue==336*3600 and mode in ("control","miner5","miner10")
    scratch=Path("seasonbend-"+case+"-"+mode+".npz")
    assert not scratch.exists() and not scratch.with_suffix(".json").exists()
    read,prepare=network.read,shadow.prepare
    changes,output={},dict(case=case,origin=issue,end=end,mode=mode)
    tables={}

    def revise(*args,**kwargs):
        net,hydro=read(*args,**kwargs)
        if mode!="control":
            assert not changes
            changes.update(bends.adjust(net,hydro,mode))
        return net,hydro

    def collect(tf,first,net,run,e,points,pool_sizes,qual_main,tool,*,rivers,gates):
        original=qd.grid(tf)
        g=shadow._solver_grid(original,net,run,{r["reach"]:r["node"]for r in rivers},gates)
        w=state.from_solver(net,run,e,points,pool_sizes,qd.qext_pools(g))
        hashes={}
        for k in history["own_water_sha256"]:
            a=getattr(w,k)
            hashes[k]=[driver.array_digest(b)for b in a] if k.startswith("basin") else driver.array_digest(a)
        if mode=="control":
            assert hashes==history["own_water_sha256"]
        assert len(g.channel_ids)==553 and w.volume.min()>0
        output.update(water=hashes,first=int(run.t0),minimum=float(w.volume.min()),changes=changes)
        times=run.t0+np.arange(w.records)*run.dt
        assert times[-1]==end and run.dt==300 and times[0]==issue-7*86400
        keep=times>=issue
        ix=[g.channel_ids.index(c)for c in IDS]
        edges=[(g.node_ids[g.net.up[j]],g.node_ids[g.net.down[j]])for j in ix]
        nodes={300,301,302,*range(335,342)}
        ext=[i for i,n in enumerate(g.qext_at) if not g.qext_pool[i] and g.node_ids[n] in nodes]
        z=np.stack([points.z[j][:,[0,-1]] for j in ix],axis=1)
        assert np.isfinite(z).all() and np.isfinite(w.flow).all()
        tables.update(ids=IDS,edges=np.array(edges,dtype=int),t=times[keep],z=z[keep],
                      xnodes=[g.node_ids[g.qext_at[i]] for i in ext],
                      step=w.qext[keep][:,ext],q=w.flow[keep][:,ix],v=w.volume[keep][:,ix])
        if mode=="control":
            b=[original.channel_ids.index(c)for c in IDS]
            assert edges==[(original.node_ids[original.net.up[j]],original.node_ids[original.net.down[j]])for j in b]
            with h5py.File(tf,"r") as h:
                span=slice(first+int(np.flatnonzero(keep)[0]),first+len(times))
                data=h["hydro/data"]
                bottom=h["hydro/geometry/channel_bottom"][:].T[b].astype(float)*FT
                tables["ref_z"]=data["channel stage"][span][:,b].astype(float)*FT+bottom[None,:,:]
                tables["ref"]=data["channel flow"][span][:,b].astype(float)*CFS
                assert tables["ref_z"].shape==tables["ref"].shape==tables["z"].shape
            raise Captured
        del w
        return prepare(tf,first,net,run,e,points,pool_sizes,qual_main,tool,rivers=rivers,gates=gates)

    with patch.object(network,"read",revise),patch.object(shadow,"prepare",collect):
        try:
            r=driver.run(base/"region",base/"run",base/"gauges.sqlite","own",21,origin=issue,end=end,
                warmup_days=7,conditional_observed_boundaries=True,dsstool=base/"runtime/dsstool")
        except Captured:
            assert mode=="control"
        else:
            assert mode!="control" and r["own_water_sha256"]==output["water"]
            for k in ("origin","end","region_sha256","observation_store_sha256","effective_inputs_sha256","held_out"):
                assert history[k]==r[k],k
            assert r["pairing"]["analysis_observation_cutoff"]==issue and r["pairing"]["identical_before_analysis"]
            output["trial"]={k:r[k] for k in ("pairing","prediction_sha256","free_mass_check","analysis_mass_check","rows")}
    np.savez_compressed(scratch,**tables)
    output["sources"]={p.name:bends.sha(p)for p in [scratch,archive,Path(__file__),Path(driver.__file__),
                              Path(bends.__file__),bends.LINES,Path(network.__file__),BASE/"bay_november_20261227/capture.py"]}
    scratch.with_suffix(".json").write_text(json.dumps(output,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    trial(Path(sys.argv[1]).resolve(),*sys.argv[2:])
