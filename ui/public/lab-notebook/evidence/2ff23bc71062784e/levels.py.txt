"""Capture water levels on the exact previously verified hydraulic histories."""
from pathlib import Path
import json
import sys
from unittest.mock import patch
import h5py
import numpy as np
from fdmr_plugins.dsm2 import operate

HERE = Path(__file__).resolve().parent
NOV = HERE.parent / "bay_november_20261227"
INLET = HERE.parent / "bay_inlet_20261227"
FINITE = HERE.parent / "bay_finite_wave_20261227"
sys.path.insert(0, str(NOV))
from capture import driver, CONTROL, Captured, qd, shadow, state, FT

WATER = {"original":NOV/"water.npz","american":INLET/"inlet-american.npz",
         "relay":FINITE/"finite-relay.npz"}


def trial(root, key):
    p = WATER[key]
    record = NOV/"hydro.json" if key=="original" else p.with_suffix(".json")
    assert json.loads(record.read_bytes())["sha256"][p.name] == driver.file_digest(p)
    with np.load(p,allow_pickle=False) as arrays:
        saved = dict(arrays)
    issue = CONTROL["origin"]
    operative = operate.solver
    result = Path("forkcase-"+key+".npz")
    assert not result.exists()
    header = {}

    def solve(net,run,specs,*args,**kwargs):
        assert run.dt==300 and not header
        assert np.array_equal(run.t0+run.dt*np.arange(len(saved["t"])),saved["t"])
        header.update(method=key,origin=issue,end=CONTROL["end"])
        if key!="original":
            i = run.qext_names.index("sac")
            node = net.node_ids.index(330)
            (j,) = [j for j,(n,_) in enumerate(run.inflow) if n==node]
            delta = saved["new"]-saved["old"]
            assert np.array_equal(saved["old"],run.qext[:,i]) and np.all(delta[saved["t"]<=issue]==0.)
            run.inflow[j] = (node,(np.asarray(run.inflow[j][1])+delta[1:]).tolist())
            run.qext[:,i] = saved["new"]
        return operative(net,run,specs,*args,**kwargs)

    def capture(tf,first,net,run,e,points,pool_sizes,qual_main,tool,*,rivers,gates):
        base = qd.grid(tf)
        g = shadow._solver_grid(base,net,run,{r["reach"]:r["node"] for r in rivers},gates)
        w = state.from_solver(net,run,e,points,pool_sizes,qd.qext_pools(g))
        ix = [g.channel_ids.index(k) for k in saved["ids"]]
        nodes = {g.node_ids[k] for j in ix for k in (g.net.up[j],g.net.down[j])}
        ext = [i for i,n in enumerate(g.qext_at) if not g.qext_pool[i] and g.node_ids[n] in nodes]
        for field,values in [("q",w.flow[:,ix]),("v",w.volume[:,ix]),("step",w.qext[:,ext])]:
            assert np.array_equal(saved[field],values),field
            header[field] = driver.array_digest(values)
        ids = [379,383,414,421]
        a = [g.channel_ids.index(c) for c in ids]
        b = [base.channel_ids.index(c) for c in ids]
        level = np.stack([points.z[j][:,[0,-1]] for j in a],axis=1)
        length = np.array([net.channels[j][2] for j in a])
        area = w.volume[:,a].astype(float)/length
        assert np.isfinite(level).all() and np.isfinite(area).all() and area.min()>0
        out = dict(ids=ids,t=saved["t"],level=level,area=area,length=length)
        if key=="original":
            with h5py.File(tf,"r") as h:
                data = h["hydro/data"]
                bottom = h["hydro/geometry/channel_bottom"][:].astype(float).T[b]*FT
                ref = data["channel stage"][first:][:,b].astype(float)*FT + bottom[None,:,:]
                ra = data["channel avg area"][first:][:,b].astype(float)*FT**2
                assert level.shape==ref.shape and np.isfinite(ref).all() and ra.min()>0
                np.testing.assert_allclose(ra*base.lengths_ft[b]*FT,
                    saved["ref_v"][:,[list(saved["ids"]).index(c) for c in ids]],rtol=1.e-12)
                out.update(ref=ref,ref_area=ra)
        np.savez_compressed(result,**out)
        files = [p,record,result,Path(driver.__file__),Path(__file__),NOV/"capture.py"]
        header["hashes"] = {k.name:driver.file_digest(k) for k in files}
        result.with_suffix(".json").write_text(json.dumps(header,indent=2,allow_nan=False)+"\n")
        raise Captured

    run = root/"20261119T1200Z-asof"
    with patch.object(operate,"solver",solve),patch.object(shadow,"prepare",capture):
        try:
            driver.own_water(root/"region",run,run/"qual_ec.inp",21,issue,dsstool=root/"runtime/dsstool")
        except Captured:
            return
        raise AssertionError("missing level capture")


if __name__=="__main__":
    trial(Path(sys.argv[1]).resolve(),sys.argv[2])
