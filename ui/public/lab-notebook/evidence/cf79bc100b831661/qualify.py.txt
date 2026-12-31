"""Independent direct-solve comparison for the candidate historical runner."""
from pathlib import Path
import json
import sys
import time
from unittest.mock import patch

import numpy as np

from basis import observations_at
from check_meters import SITES,score
from fdmr_plugins.fvcom.historical import HistoricalOutflow
from qdiag import (REGION, boundary, correct, edge_flux, exchange, load_inputs, sites,
                   summaries)
from recovery import Recovery, section_flux


def compare(root):
    m,f,grid,obs,_,_,support = load_inputs(root,"20261230T2100Z")
    net,_,unit,_ = boundary(m,f)
    added = obs - correct.tidal_mean(net,3600/support["step_s"])
    z = f["level"]
    rec = Recovery(m)
    meters = {k:v["node"] for k,v in sites(m,unit,added).items() if k in SITES}
    measured = {k:observations_at(root.parent/"meters219",k,grid) for k in meters}
    start = time.process_time()
    mode = HistoricalOutflow(m,rec.join,rec.sea)
    cost = time.process_time()-start
    p = mode.potential
    actual = np.empty((2,*z.shape),np.float32)
    exact = np.empty_like(actual)
    charge = []
    rel = []
    intercepted = {}
    def observe(v,a,b):
        intercepted["value"] = v
        return project(v,a,b)
    project = p.nodal_velocity
    direct = p.solve_with_pressure
    def solve(d,join,load):
        intercepted["direct"] = True
        return direct(d,join,load)

    direct_cpu = 0.
    with patch.object(p,"nodal_velocity",observe),patch.object(p,"solve_with_pressure",solve):
        for i in range(len(grid)):
            d = m.depth+z[i]
            intercepted.clear()
            now = time.process_time()
            correction = mode.velocity(z[i],added[i])
            cost += time.process_time()-now
            assert "value" in intercepted
            now = time.process_time()
            base,sea,phi = rec.potential.solve_with_pressure(d,rec.join,rec.inflow(d))
            exact[:,i] = rec.recover(base,sea,d)*added[i]
            direct_cpu += time.process_time()-now
            actual[:,i] = correction
            raw = np.array([f["u"][i],f["v"][i]])
            saved = (raw+correction).astype(np.float32).astype(float)
            q = edge_flux(m,rec.en,*(saved-raw),z[i])
            charge.append([-q[rec.trace.join].sum(),q[rec.trace.sea].sum(),q[rec.land].sum()])
            if not intercepted.get("direct"):
                weights = p.area*d[p.tri].mean(1)
                v = -np.einsum("ti,tij->tj",phi[p.tri],p.gradient)
                defect = v - intercepted["value"]
                energy = lambda uv: weights @ np.sum(uv**2,axis=1)
                rel.append(np.sqrt(energy(defect)/energy(v)))
            if i%500==0:
                print(i, "projected",len(rel),"peak",max(rel,default=0.), flush=True)

    d = abs(np.array(charge).T-np.vstack([added,added,added*0]))
    out = dict(support=support,projected_frames=len(rel),direct_frames=len(grid)-len(rel),
               basis_dimension=mode.library.basis.shape[1], peak_pressure_fraction=float(max(rel,default=0.)),
               peak_saved_flux_miss_m3_s=np.max(d,1).tolist(),
               saved_failures=(d>.01+2e-6*abs(added)).sum(1).tolist(),
               candidate_cpu_s=cost,direct_cpu_s=direct_cpu)
    box = (m.lon>-122.56)&(m.lon< -122.225)&(m.lat>37.93)&(m.lat<38.25)
    e = 100*np.hypot(*(actual-exact))
    out["velocity_difference_cm_s"] = {
        k:dict(rms=float(np.sqrt(np.mean(e[:,idx]**2))),peak=float(e[:,idx].max()))
        for k,idx in [("all",np.ones(len(m.x),bool)),("deep",box&(m.depth>=8)),("shoal",box&(m.depth<3))]}
    for label,values in [("direct",exact),("candidate",actual)]:
        q = section_flux(m,dict(u=values[0],v=values[1],level=z),exchange.load(REGION))
        report = dict(sections={k:summaries(v-added) for k,v in q.items()})
        for station,j in meters.items():
            vec = 100*(values[:,:,j]+np.array([f["u"][:,j],f["v"][:,j]])).T
            y = measured[station]
            k = np.isfinite(y).all(1)
            report[station] = {"n":int(k.sum()),**score(vec,y,k)}
        out[label] = report
    assert len(rel)>0 and out["peak_pressure_fraction"]<=.005
    assert out["saved_failures"]==[0,0,0]
    return out


if __name__=="__main__":
    root,dest = map(Path,sys.argv[1:3])
    out = compare(root)
    with dest.open("x") as fp:
        json.dump(out,fp,indent=2,allow_nan=False)
        fp.write("\n")
