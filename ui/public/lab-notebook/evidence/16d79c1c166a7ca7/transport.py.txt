"""Run transport on verified alternatives to the future Sacramento discharge."""
import json
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.dsm2 import operate, shadow_transport

HERE = Path(__file__).resolve().parent
NOV = HERE.parent / "bay_november_20261227"
INLET = HERE.parent / "bay_inlet_20261227"
FINITE = HERE.parent / "bay_finite_wave_20261227"
sys.path.insert(0, str(NOV))
from capture import driver, CONTROL

METHODS = {"mean": NOV/"held.npz", "american": INLET/"inlet-american.npz",
           "relay": FINITE/"finite-relay.npz"}


def trial(base, key):
    path = METHODS[key]
    receipt = NOV/"forcing.json" if key=="mean" else path.with_suffix(".json")
    info = json.loads(receipt.read_bytes())
    assert info["sha256"][path.name] == driver.file_digest(path)
    with np.load(path,allow_pickle=False) as a:
        saved = dict(a)
    issue = CONTROL["origin"]
    assert issue == info["issue"]
    pre = saved["t"] <= issue
    assert np.array_equal(saved["old"][pre],saved["new"][pre])
    assert np.isfinite(saved["new"]).all() and saved["new"][~pre].min()>=0
    adjust = saved["new"] - saved["old"]
    original, prepare = operate.solver, shadow_transport.prepare
    checks = {}

    def substitute(net,run,specs,*args,**kwargs):
        assert not checks and run.qext_names.count("sac")==1
        j = run.qext_names.index("sac")
        node = net.node_ids.index(330)
        (i,) = [i for i,(n,_) in enumerate(run.inflow) if n==node]
        assert np.array_equal(run.qext[:,j],saved["old"])
        assert np.array_equal(run.t0+run.dt*np.arange(len(adjust)),saved["t"])
        q = np.asarray(run.inflow[i][1])
        run.inflow[i] = (node,(q+adjust[1:]).tolist())
        run.qext[:,j] = saved["new"]
        volume = run.dt*(run.theta*adjust[1:]+(1-run.theta)*adjust[:-1]).sum()
        np.testing.assert_allclose(volume,info["applied_volume_change_m3"],rtol=1e-9,atol=.01)
        checks.update(adjustment_m3=float(volume),pre=int(pre.sum()))
        return original(net,run,specs,*args,**kwargs)

    def compare(*args,**kwargs):
        ready = prepare(*args,**kwargs)
        g,w = ready.grid,ready.water
        ix = [g.channel_ids.index(c) for c in saved["ids"]]
        nodes = {g.node_ids[k] for j in ix for k in (g.net.up[j],g.net.down[j])}
        ext = [i for i,n in enumerate(g.qext_at) if not g.qext_pool[i] and g.node_ids[n] in nodes]
        for k,values in [("q",w.flow[:,ix]),("v",w.volume[:,ix]),("step",w.qext[:,ext])]:
            assert np.array_equal(saved[k],values),k
            checks[k] = driver.array_digest(values)
        return ready

    with patch.object(operate,"solver",substitute),patch.object(shadow_transport,"prepare",compare):
        result = driver.run(base/"region",base/"20261119T1200Z-asof",base/"gauges.sqlite",
                            "own",21,dsstool=base/"runtime/dsstool")
    for field in ("origin","end","effective_inputs_sha256","settings","held_out","given","analysis",
                  "region_sha256","archived_inputs_sha256","observation_store_sha256","tidefile_sha256"):
        assert result[field] == CONTROL[field], field
    for field in ("initial_state_sha256","branch_state_sha256","branch_record","analysis_observation_cutoff"):
        assert CONTROL["pairing"][field] == result["pairing"][field],field
    assert result["pairing"]["identical_before_analysis"] and "step" in checks
    for field in ("analysis_mass_check","free_mass_check"):
        assert abs(result[field]["unaccounted_over_mass"])<1.e-6
    for a,b in zip(result["rows"],CONTROL["rows"],strict=True):
        assert all(a[k]==b[k] for k in a if k not in ("free","assimilated"))
    keep = ("origin","end","analysis","pairing","prediction_sha256","free_mass_check",
            "analysis_mass_check","own_water_sha256","rows")
    paths = [path,receipt,Path(__file__),NOV/"capture.py",Path(driver.__file__)]
    out = {k:result[k] for k in keep}
    out.update(method=key,checks=checks,inputs=len(result["effective_inputs_sha256"]),
               hashes={p.name:driver.file_digest(p) for p in paths})
    file = Path("saltwave-"+key+".json")
    assert not file.exists()
    file.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    trial(Path(sys.argv[1]).resolve(),sys.argv[2])
