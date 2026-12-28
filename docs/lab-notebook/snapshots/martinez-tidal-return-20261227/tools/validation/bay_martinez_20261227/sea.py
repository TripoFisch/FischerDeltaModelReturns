"""Controlled Martinez boundary trials on the archived November own-water solution."""
import copy, hashlib, json, sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'assimilation'))
import forecast_origin as engine
from fdmr_plugins.dsm2 import driver as study

sys.path.insert(0,str(HERE.parent/'martinez_filtering'))
import boundary

MRZ = HERE.parent/"bay_port_20261227/nov19-profile.npz"
MODES = ("repeat","harmonic","observed")


def forecast(t, ec, future, mode):
    """Only pre-issue concentration is available to the two forecast branches."""
    assert np.all(np.diff(t)==300) and t[-1]%3600==0
    assert np.all(np.diff(future)==300) and future[0]==t[-1]+300
    if mode=="repeat":
        cycle = ec[-298:]  # 24 h 50 min at the source clock
        assert len(cycle)==298
        return np.resize(cycle,len(future))
    if mode!="harmonic":
        raise ValueError("an observed input is not a forecast")
    # Use instantaneous, hourly DSS inputs, never count the held copies as data.
    hourly = ec[t%3600==0][-168:]
    assert len(hourly)==168 and np.isfinite(hourly).all()
    hours = np.arange(-167,1)
    def terms(h):
        phase = 2*np.pi*h[:,None]/np.array([12.4206,23.9345])
        return np.column_stack((np.cos(phase),np.sin(phase)))
    matrix = np.column_stack([np.ones(168),hours/168,terms(hours)])
    coef,_,rank,_ = np.linalg.lstsq(matrix,hourly,rcond=None)
    assert rank==6
    h = (future-t[-1])//3600
    return np.maximum(0.,hourly[-25:].mean()+terms(h)@coef[2:])


def observed(times, original):
    """Deliberately non-predictive. Use future values only in this branch."""
    with np.load(MRZ,allow_pickle=False) as f:
        measurements = f["mrz"]
    assert len(measurements)==306 and np.all(np.diff(measurements[:,0])>0)
    ix = np.searchsorted(measurements[:,0], times, side="right")-1
    return np.where(ix>=0,measurements[ix,1],original)


def run(base,mode):
    assert mode in MODES
    control=HERE.parent/"bay_marsh_20261227/november.json"
    old=json.loads(control.read_bytes())
    folder=base/"20261119T1200Z-asof"
    meta=[r for r in study.read(folder/"qual_ec.inp").rows("NODE_CONCENTRATION") if r["NAME"].lower()=="mtz" and r["VARIABLE"].lower()=="ec"]
    assert len(meta)==1 and int(meta[0]["NODE_NO"])==361 and "/RSAC054/EC//1HOUR/" in meta[0]["PATH"] and meta[0]["FILLIN"].lower()=="last"
    original=engine.paired
    trace={}
    def compare(water,src,grid,first,last,state,origin,*others):
        node=grid.node_ids.index(361)
        assert set(src.boundary)=={node} and grid.dt==300
        t=grid.t0+grid.dt*np.arange(last+1)
        issue=int(np.where(t==origin)[0][0])
        work=copy.deepcopy(src)
        ec=src.boundary[node]
        # Candidate receives only archived input history to origin and future times.
        if mode=="observed":
            prediction=observed(t[issue+1:],ec[issue+1:])
        else:
            prediction=forecast(t[:issue+1].copy(),ec[:issue+1].copy(),t[issue+1:].copy(),mode)
        qin,qout=boundary.stage_exchange(water,grid,node)
        trace.update(qin=qin,qout=qout)
        assert np.isfinite(prediction).all() and np.min(prediction)>=0
        work.boundary[node][issue+1:]=prediction
        assert np.array_equal(work.boundary[node][:issue+1],ec[:issue+1])
        trace.update(t=t,old=ec,new=work.boundary[node])
        return original(water,work,grid,first,last,state,origin,*others)
    with patch.object(engine,"paired",compare):
        result=engine.run(base/"region",folder,base/"gauges.sqlite","own",21,dsstool=base/"runtime/dsstool")
    for k in ("origin","end","held_out","analysis","own_water_sha256","region_sha256",
              "observation_store_sha256","effective_inputs_sha256","settings"):
        assert old[k]==result[k],k
    # effective_inputs_sha256 in driver.run hashes original sources before patched paired runs.
    # Save replacement as its own trace with provenance.
    for k in ("analysis_observation_cutoff","initial_state_sha256","branch_state_sha256","branch_time"):
        assert old["pairing"][k]==result["pairing"][k],k
    np.savez_compressed(mode+".npz",**trace)
    out={k:result[k] for k in ("origin","end","prediction_sha256","pairing","free_mass_check",
          "analysis_mass_check","held_out","rows","analysis","own_water_sha256")}
    out["sha256"]={p.name:engine.file_digest(p) for p in [Path(__file__),control,Path(engine.__file__),Path(mode+".npz"),Path(boundary.__file__),MRZ]}
    out["mode"]=mode
    Path(mode+".json").write_text(json.dumps(out,allow_nan=False,indent=2)+"\n")

if __name__=="__main__":run(Path(sys.argv[1]).resolve(),sys.argv[2])
