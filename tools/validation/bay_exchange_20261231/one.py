"""Single pressure mode at varying depth. No velocity observations enter the correction."""
from pathlib import Path
import json
import sys
import time
import numpy as np

from basis import Reduced, observations_at
from qdiag import (REGION, boundary, correct, edge_flux, exchange, load_inputs, sites, summaries)
from recovery import Recovery, section_flux
from check_meters import SITES,score


class One:
    def __init__(self,rec):
        p = rec.potential
        self.rec = rec
        b = Reduced(rec,[0])
        phi = b.snapshot(rec.m.depth)
        grad = np.einsum("ti,tij->tj",phi[p.tri],p.gradient)
        fraction = p.area * (grad**2).sum(1) / 3
        self.weight = np.bincount(p.tri.ravel(),np.repeat(fraction,3),minlength=p.n)
        self.pressure = phi[rec.join].mean(1)
        self.fixed = self.pressure@rec.inflow(rec.m.depth)
        np.testing.assert_allclose(self.fixed,self.weight@rec.m.depth,rtol=1e-7)

    def mode(self,d,frozen):
        rec = self.rec
        if np.any(d<=0):
            return rec.mode(d,"full")
        amount = self.fixed if frozen else self.pressure@rec.inflow(d)
        scale = amount/(d@self.weight)
        return rec.recover(scale*rec.steady,rec.reaction,d)


def compare(root):
    cfg = exchange.load(REGION)
    m,f,grid,obs,_,_,support = load_inputs(root,"20261230T2100Z")
    rec = Recovery(m)
    model = One(rec)
    net,_,unit,_ = boundary(m,f)
    added = obs - correct.tidal_mean(net,3600/support["step_s"])
    z = f["level"]
    meters = {k:v["node"] for k,v in sites(m,unit,added).items() if k in SITES}
    measured = {k:observations_at(root.parent/"meters219",k,grid) for k in meters}
    periods = dict(development=slice(0,len(grid)//2),validation=slice(len(grid)//2,None),all=slice(None))
    groups = dict(mesh=np.ones(len(m.x),bool),deep=m.depth>=8,shoal=m.depth<3)
    # Test the exact identity for uniform scaling of the whole depth field.
    check = {}
    for a in (.75,1.375):
        for frozen in (True,False):
            v = model.mode(a*m.depth,frozen)
            expected = rec.mode(m.depth,"trace")/a
            check[f"{a}_{frozen}"] = float(abs(v-expected).max())
    report = dict(control_max_m_s=check)
    for method in ("one","frozen"):
        start = time.process_time()
        change = np.empty((2,*z.shape),np.float32)
        error = []
        for i in range(len(grid)):
            d = m.depth+z[i]
            uv = model.mode(d,method=="frozen") * added[i]
            base = np.array([f["u"][i],f["v"][i]])
            rounded = (base+uv).astype(np.float32).astype(float)
            change[:,i] = rounded-base
            q = edge_flux(m, rec.en, *(rounded-base), z[i])
            error.append([-q[rec.trace.join].sum(),q[rec.trace.sea].sum(),q[rec.land].sum()])
        record = dict(cpu_s=time.process_time()-start)
        miss = abs(np.array(error).T - np.vstack([added,added,added*0]))
        record["peak_error_m3_s"] = miss.max(1).tolist()
        record["failed"] = (miss>.01+2e-6*abs(added)).sum(1).tolist()
        record["peaks_m_s"] = {k:float(np.hypot(*change[:,:,ix]).max()) for k,ix in groups.items()}
        sections = section_flux(m,dict(u=change[0],v=change[1],level=z),cfg)
        record["sections"] = {k:summaries(q-added) for k,q in sections.items()}
        for panel,sl in periods.items():
            rows = {}
            for station,j in meters.items():
                vec = 100*(change[:,:,j]+np.array([f["u"][:,j],f["v"][:,j]])).T
                obs = measured[station][sl]
                rows[station] = score(vec[sl],obs,np.isfinite(obs).all(1))
            record[panel] = rows
        report[method] = record
    return report


if __name__=="__main__":
    root,dest = map(Path,sys.argv[1:3])
    report = compare(root)
    with dest.open("x") as fp:
        json.dump(report,fp,indent=2,allow_nan=False)
        fp.write("\n")
