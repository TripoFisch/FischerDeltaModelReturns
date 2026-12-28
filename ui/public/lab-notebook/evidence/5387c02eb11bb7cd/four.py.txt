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
sys.path.insert(0,str(HERE.parent/'bay_martinez_20261227'))
import hours
import spring

MRZ = HERE.parent/"bay_port_20261227/nov19-profile.npz"
MODES = ("mrz-resolved","mrz-fixed")


def forecast(t, ec, future, mode):
    # Apply the previously frozen four-component estimate, including its time cutoff.
    reported,digest=hours.archive()
    origin=int(t[-1])
    obs={k:v for k,v in reported.items() if k<=origin}
    assert max(obs)==origin and origin%3600==0
    raw=np.array([obs.get(origin+h*3600,np.nan) for h in range(1-spring.N,1)])
    valid=np.flatnonzero(np.isfinite(raw))
    assert len(valid)>=.9*spring.N and valid[0]<=6 and valid[-1]==spring.N-1 and np.diff(valid).max()<=6
    x=np.interp(np.arange(spring.N),valid,raw[valid])
    print("history",len(valid),digest)
    return spring.resolved(x,(future-origin)//3600)

def constrained(values, original, inflow):
    """Use forecast water only. Preserve the imported amount in every lunar day."""
    out=values.copy()
    for i in range(0,len(values),298):
        span=slice(i,i+298)
        q=inflow[span].astype(float)
        if not np.any(q>0):
            continue
        anomaly=np.average(values[span]-original[span],weights=q)
        out[span]-=np.where(q>0,anomaly,0.)
        assert np.isclose(q@out[span],q@original[span],rtol=1.e-12,atol=1.e-4)
    assert np.min(out)>=0 and np.array_equal(out[inflow==0],values[inflow==0])
    return out


def earlier(base,origin):
    import sqlite3
    path=base/"gauges.sqlite"
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        rows=db.execute("SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON o.series_id=s.id "
             "WHERE s.site='MRZ' AND s.parameter='specific_conductance' AND s.source='cdec' "
             "AND o.t>? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",(origin-28*86400,origin)).fetchall()
    assert all(r[2]=="uS/cm" for r in rows)
    return np.array([r[:2] for r in rows],dtype=float).reshape((-1,2))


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
        prediction=forecast(t[:issue+1],ec[:issue+1],t[issue+1:],mode)
        qin,qout=boundary.stage_exchange(water,grid,node)
        if mode=="mrz-fixed":
            prediction=constrained(prediction,ec[issue+1:],qin[issue+1:])
        trace.update(qin=qin,qout=qout,prior=earlier(base,origin))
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
    out["sha256"]={p.name:engine.file_digest(p) for p in [Path(__file__),control,Path(engine.__file__),Path(mode+".npz"),Path(boundary.__file__),MRZ,Path(spring.__file__),Path(hours.__file__)]}
    out["mode"]=mode
    Path(mode+".json").write_text(json.dumps(out,allow_nan=False,indent=2)+"\n")

if __name__=="__main__":run(Path(sys.argv[1]).resolve(),sys.argv[2])
