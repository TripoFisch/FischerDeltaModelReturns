"""Reapply exactly the registered inlet substitution through conductivity transport."""
from pathlib import Path
import json
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import operate

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/"bay_november_20261227"
sys.path.insert(0,str(PREV))
from capture import CONTROL, driver


def trial(base):
    receipt=json.loads((PREV/"forcing.json").read_bytes())
    assert driver.file_digest(PREV/"held.npz")==receipt["sha256"]["held.npz"]
    with np.load(PREV/"held.npz",allow_pickle=False) as f:
        stored=dict(f)
    dt=300
    mask=stored["t"]<=CONTROL["origin"]
    assert np.array_equal(stored["new"][mask],stored["old"][mask])
    assert np.allclose(stored["new"][~mask],receipt["mean"])
    old_solver=operate.solver
    paired=driver.paired
    checks={}

    def replace_inlet(net,run,specs,*args,**kwargs):
        assert run.qext_names.count("sac")==1 and run.dt==dt
        j=run.qext_names.index("sac")
        node=net.node_ids.index(330)
        (k,)=[i for i,(n,_) in enumerate(run.inflow) if n==node]
        assert np.array_equal(stored["t"],run.t0+dt*np.arange(run.steps+1))
        assert np.array_equal(run.qext[:,j],stored["old"])
        delta=stored["new"]-stored["old"]
        q=np.asarray(run.inflow[k][1])
        run.inflow[k]=(node,(q+delta[1:]).tolist())
        run.qext[:,j]=stored["new"]
        applied=dt*(run.theta*delta[1:]+(1-run.theta)*delta[:-1]).sum()
        assert abs(applied-receipt["applied_volume_change_m3"])<1e-4
        checks["applied_m3"]=float(applied)
        return old_solver(net,run,specs,*args,**kwargs)

    def match(water,src,grid,*args,**kwargs):
        ix=[grid.channel_ids.index(int(i)) for i in stored["ids"]]
        for name,k in (("flow","q"),("volume","v")):
            arr=getattr(water,name)[:,ix]
            assert np.array_equal(arr,stored[k])
            checks[name]=driver.array_digest(arr)
        return paired(water,src,grid,*args,**kwargs)

    with patch.object(operate,"solver",replace_inlet),patch.object(driver,"paired",match):
        result=driver.run(base/"region",base/"20261119T1200Z-asof",base/"gauges.sqlite",
                          "own",21,dsstool=base/"runtime/dsstool")
    keys=("origin","end","held_out","settings","observation_store_sha256","region_sha256",
          "effective_inputs_sha256","analysis")
    checks["match"]={key:result[key]==CONTROL[key] for key in keys}
    checks["states"]={k:result["pairing"][k]==CONTROL["pairing"][k]
                      for k in ("initial_state_sha256","branch_state_sha256",
                                "analysis_observation_cutoff","branch_time")}
    keep=("origin","end","own_water_sha256","analysis","prediction_sha256","pairing",
          "rows","free_mass_check","analysis_mass_check","held_out_by_station")
    out={k:result[k] for k in keep}
    out["checks"]=checks
    out["sources"]={p.name:driver.file_digest(p) for p in
                    [Path(__file__),Path(driver.__file__),PREV/"forcing.json",PREV/"held.npz",
                     PREV/"capture.py",PREV.parent/"bay_marsh_20261227/november.json"]}
    Path("inlet.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    trial(Path(sys.argv[1]).resolve())
