"""Test precision, physical mode propagation and a fast tangent pressure approximation."""
from pathlib import Path
import json
import sys
import time

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import factorized

from qdiag import (REGION, boundary, correct, edge_flux, exchange, integrated,
                   load_inputs, sites, summaries)
from recovery import Recovery, section_flux


class HigherOrder(Recovery):
    """One fixed-stiffness factorization for the wet reference state and its first variation."""
    def __init__(self,m):
        super().__init__(m)
        p = self.potential
        A = self.element_stiffness(m.depth)
        mat = coo_matrix((A.ravel(),(p.rows,p.cols)),shape=(p.n,p.n)).tocsc()
        self.free = k = np.setdiff1d(np.arange(p.n),np.unique(self.sea))
        self.solve = factorized(mat[k][:,k])
        self.state = np.zeros(p.n)
        self.state[k] = self.solve(self.rhs(m.depth)[k])

    def element_stiffness(self,d):
        p = self.potential
        return p.stiffness * d[p.tri].mean(axis=1)[:,None,None]

    def rhs(self,d):
        return np.bincount(self.join.ravel(),np.repeat(.5*self.inflow(d),2),minlength=len(d))

    def mode(self,d,name):
        if name=="transport":
            return self.recover(self.steady*(self.m.depth/d),self.reaction,d)
        if name!="tangent":
            return super().mode(d,name)
        p,k = self.potential,self.free
        A = self.element_stiffness(d)
        rhs = self.rhs(d)
        def apply(phi):
            e = np.einsum("tij,tj->ti",A,phi[p.tri])
            return np.bincount(p.tri.ravel(),e.ravel(),minlength=p.n)
        phi = self.state.copy()
        phi[k] += self.solve((rhs-apply(phi))[k])
        velocity = -np.einsum("ti,tij->tj",phi[p.tri],p.gradient)
        uv = np.array([np.bincount(p.tri.ravel(),np.repeat(v*p.area,3),minlength=p.n)
                       for v in velocity.T]) / p.node_area
        reaction = rhs-apply(phi)
        keep = np.unique(self.sea)
        sea_q = np.zeros_like(reaction)
        sea_q[keep] = reaction[keep]/reaction[keep].sum()
        return self.recover(uv,sea_q,d)


def flux(m,en,v,z,exact=False):
    if not exact:
        return edge_flux(m,en,*v,z)
    a,b = en[:,:2].astype(int).T
    va,vb = (v[0,k]*en[:,2]+v[1,k]*en[:,3] for k in (a,b))
    h = m.depth + z
    return integrated(va,vb,h[a],h[b])


def precision(m,rec,base,z,delta,amount):
    """Difference of endpoint fluxes after writing the sum as F32."""
    t,en = rec.trace,rec.en
    field = (base+delta).astype(np.float32)
    report = {}
    for dtype in (np.float32,np.float64):
        q = flux(m,en,field.astype(dtype),z) - flux(m,en,base.astype(dtype),z)
        label = "native" if dtype==np.float32 else "double"
        report[label+"_join"] = -q[t.join].sum()-amount
        report[label+"_ocean"] = q[t.sea].sum()-amount
        report[label+"_land"] = q[rec.land].sum()
    q = flux(m,en,delta,z,True)
    report["exact_join"] = -q[t.join].sum()-amount
    report["exact_ocean"] = q[t.sea].sum()-amount
    report["exact_land"] = q[rec.land].sum()
    return report


def diagnose(root,methods):
    m,f,grid,obs,_,_,support = load_inputs(root,"20261230T2100Z")
    rec = HigherOrder(m)
    net,_,unit,_ = boundary(m,f)
    added = obs - correct.tidal_mean(net,3600/support["step_s"])
    z = f["level"]
    gauges = {k:v["node"] for k,v in sites(m,unit,added).items() if "node" in v}
    out = {}
    for method in methods:
        duration,report = 0.,{}
        delta = np.zeros((2,*z.shape),np.float32)
        for i in range(len(z)):
            base = np.stack([f["u"][i],f["v"][i]])
            start = time.process_time()
            change = rec.mode(m.depth+z[i],method)*added[i]
            duration += time.process_time()-start
            delta[:,i] = change
            errors = precision(m,rec,base,z[i],change,added[i])
            for k,v in errors.items():
                report.setdefault(k,[]).append(v)
        mean_speed = np.hypot(*delta)
        fluxes = section_flux(m,dict(u=delta[0],v=delta[1],level=z),exchange.load(REGION))
        out[method] = dict(cpu_s=duration,peak_m_s=float(mean_speed.max()),
                           precision={k:dict(**summaries(v),peak=float(max(abs(np.asarray(v)))),
                                             flagged=int(np.sum(abs(np.asarray(v))>.01+2e-6*abs(added))))
                                      for k,v in report.items()},
                           sites={k:float(mean_speed[:,i].mean()*100) for k,i in gauges.items()},
                           interior={k:summaries(y-added) for k,y in fluxes.items()})
        print(method,round(duration,2),{k:d["flagged"] for k,d in out[method]["precision"].items()},flush=True)
    return out


if __name__=="__main__":
    root,dest = map(Path,sys.argv[1:3])
    report = diagnose(root,("trace","transport","tangent","full"))
    with dest.open("x") as fp:
        json.dump(report,fp,indent=2,allow_nan=False)
        fp.write("\n")
