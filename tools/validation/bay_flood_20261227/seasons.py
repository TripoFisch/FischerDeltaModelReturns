"""Compare flood and ebb at observed hours of published conditional replays."""
from pathlib import Path
import hashlib
import io
import json
import sys
import tarfile

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"bay_martinez_20261227"
sys.path.insert(0,str(PRIOR))
import hours


def moment(m,v,q):
    change=m-v
    return dict(n=len(m),bias=float(change.mean()),rms=float(np.mean(change**2)**.5),
                model=float(m.mean()),observed=float(v.mean()),weighted=float(np.average(v,weights=q)),
                weighted_model=float(np.average(m,weights=q)),
                covariance=float(np.mean((v-v.mean())*(q-q.mean()))))


def by_flow(x,y,q):
    assert len(x)==len(y)==len(q)
    out = {"n":len(q)}
    if len(q):
        out["mean"] = float(y.mean())
        out["positive_share"] = float(np.mean(q>0))
        for k,ix in (("flood",q>0),("ebb",q<0)):
            if ix.any():
                out[k] = moment(x[ix],y[ix],abs(q[ix]))
        if "flood" in out:
            out["penalty"] = out["flood"]["weighted"]-float(y.mean())
    return out


def evaluate():
    obs,sha = hours.archive()
    archive = hours.ARCHIVE
    meta = json.loads((archive/"evidence-manifest.json").read_bytes())
    cases = {}
    with tarfile.open(archive/"evidence.tar.gz") as tar:
        for label in ("oct03","nov02","storm_nov17"):
            name = label+".npz"
            b = tar.extractfile(name).read()
            assert hashlib.sha256(b).hexdigest()==meta["members"][name]["sha256"]
            with np.load(io.BytesIO(b),allow_pickle=False) as z:
                t = z["boundary_times_5min"]
                q, ebb = z["martinez_qin_m3s"],z["martinez_qout_m3s"]
                x = z["frozen_control_boundary_5min"]
            assert len(t)==len(q)==len(ebb)==len(x)==14*288
            assert np.all(np.diff(t)==300) and np.all((q>=0)&(ebb>=0)&(q*ebb==0))
            good = np.array([int(k) in obs for k in t])
            raw = np.array([obs[int(k)] for k in t[good]])
            assert np.all(t[good]%3600==0)
            rows = by_flow(x[good],raw,(q-ebb)[good])
            # Coverage is on the common hourly grid, independent of what happened between readings.
            hr = t%3600==0
            rows.update(missing=int(hr.sum()-len(raw)), origin=int(t[0])-300, end=int(t[-1]),
                        influx_m3=float(q.sum()*300), outflux_m3=float(ebb.sum()*300),
                        matched_inflow_fraction=float(q[good].sum()/q[hr].sum()),
                        matched_outflow_fraction=float(ebb[good].sum()/ebb[hr].sum()),
                        input_flood=float(np.average(x,weights=q)),input_time=float(x.mean()),
                        full_flood_share=float(np.mean(q>0)))
            cases[label]=rows
    return dict(cases=cases,archive=sha,inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (Path(__file__),Path(hours.__file__),archive/"evidence-manifest.json")})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
