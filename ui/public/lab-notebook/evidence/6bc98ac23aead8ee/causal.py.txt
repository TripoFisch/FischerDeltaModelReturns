"""Online Galerkin pressure trial with a reference-energy error certificate."""
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import time

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import factorized, spsolve

from basis import observations_at
from check_meters import SITES,score
from qdiag import (boundary, correct, edge_flux, load_inputs, sites,
                   summaries)
from recovery import Recovery


class Causal:
    def __init__(self, rec, tolerance=.01, capacity=12,factor=2):
        self.factor = factor
        self.rec = rec
        p = self.p = rec.potential
        self.tol = tolerance
        self.limit = capacity
        self.sea = np.unique(rec.sea)
        self.free = np.setdiff1d(np.arange(p.n),self.sea)
        self.still = rec.m.depth[p.tri].mean(1)
        self.V = np.empty((p.n,0))
        self.solver = None
        if np.all(rec.m.depth>0) and len(self.free):
            K = self.matrix(self.still)
            self.K = K
            try:
                self.solver = factorized(K[self.free][:,self.free].tocsc())
            except RuntimeError:
                pass

    def matrix(self,h):
        p = self.p
        return coo_matrix(((p.stiffness*h[:,None,None]).ravel(), (p.rows,p.cols)),
                          shape=(p.n,p.n)).tocsr()

    def append(self,phi):
        if self.V.shape[1]>=self.limit:
            return
        v = phi.copy()
        for _ in range(2):
            v -= self.V @ (self.V.T @ (self.K@v))
        norm = v @ (self.K@v)
        if norm<=1e-13 * phi@(self.K@phi):
            return
        self.V = np.column_stack([self.V,v/np.sqrt(norm)])
        p = self.p
        self.U = np.einsum("tik,tij->tjk",self.V[p.tri],p.gradient)
        self.A = np.ascontiguousarray(np.einsum("tik,til,t->tkl",self.U,self.U,p.area).reshape(len(p.tri),-1))

    def velocity(self,phi,h,b):
        p = self.p
        grad = np.einsum("ti,tij->tj",phi[p.tri],p.gradient)
        residual = b - np.bincount(p.tri.ravel(),np.einsum("tj,tij,t->ti",grad,p.gradient,p.area*h).ravel(),
                                   minlength=p.n)
        return grad,residual

    def raw(self,grad):
        p = self.p
        return -np.array([np.bincount(p.tri.ravel(),np.repeat(v*p.area,3),minlength=p.n)
                          for v in grad.T])/p.node_area

    def project(self,d):
        rec,p = self.rec,self.p
        if self.solver is None or np.any(d<=0):
            return rec.mode(d,"full"),"direct_graph",0.,None
        h = d[p.tri].mean(1)
        rho = h/self.still
        if rho.min()<1/self.factor or rho.max()>self.factor:
            return rec.mode(d,"full"),"direct_range",0.,None
        shares = rec.inflow(d)
        b = np.bincount(rec.join.ravel(),np.repeat(.5*shares,2),minlength=p.n)
        reason = "direct_start"
        k = self.V.shape[1]
        if k:
            alpha = np.linalg.solve((h@self.A).reshape(k,k),self.V.T@b)
            phi = self.V @ alpha
            grad,r = self.velocity(phi,h,b)
            reaction = r[self.sea]
            reason = "direct_reaction"
            if reaction.min()>=-1e-12 and abs(reaction.sum()-1)<=.02:
                defect = r[self.free]
                energy = float(b@phi)
                bound = float(np.sqrt(max(0,defect@self.solver(defect))/(rho.min()*energy)))
                reason = "direct_bound"
                if bound<=self.tol:
                    out = np.zeros(p.n)
                    out[self.sea] = reaction/reaction.sum()
                    uv = rec.recover(self.raw(grad),out,d)
                    return uv,"project",bound,phi
        K = self.matrix(h)
        phi = np.zeros(p.n)
        phi[self.free] = spsolve(K[self.free][:,self.free].tocsc(),b[self.free])
        grad,r = self.velocity(phi,h,b)
        self.append(phi)
        return rec.recover(self.raw(grad),r,d),reason,0.,phi


def mesh(skew,depth):
    n,m = 21,6
    x,y = np.meshgrid(np.arange(n)*50.,np.arange(m)*50.)
    idx = np.arange(n*m).reshape(m,n)
    l,r,b,a = (v.flatten() for v in (idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]))
    tri = np.vstack([np.c_[l,r,b],np.c_[b,a,l]])
    edges = {name:np.c_[idx[:-1,k],idx[1:,k]].tolist() for name,k in (("delta",0),("coast",-1))}
    return SimpleNamespace(x=(x+skew*y).ravel(),y=y.ravel(),tri=tri,
                           depth=np.full(n*m,depth,dtype=float),edges=edges)


def checks(factor=2):
    out = {}
    m = mesh(0.,4.)
    rec = Recovery(m)
    trial = Causal(rec,factor=factor)
    for stage in (-.5,0.,1.25,-.75,5.*factor):
        v,mode,bound,_ = trial.project(m.depth+stage)
        out[str(stage)] = dict(path=mode,
            max_error=float(abs(v[0] - 1/(250*(4+stage))).max()),bound=bound)
        assert out[str(stage)]["max_error"] < 1e-12
    assert out[str(5.*factor)]["path"]=="direct_range"
    blocked = np.where(m.x==500.,-1.,4.)
    try:
        trial.project(blocked)
        raise AssertionError("closed path incorrectly accepted")
    except ValueError as e:
        assert "wet path" in str(e)
        out["blocked"] = str(e)
    # Evolving forcing without lookahead on a fresh, nonuniform, skew mesh.
    m = mesh(.3,3.)
    m.depth += 1.3*np.sin(m.x/200.)+.003*m.y
    rec = Recovery(m)
    histories = []
    for tail in (.6,-.6):
        trial = Causal(rec,factor=factor)
        seq = []
        methods = []
        for h in (0.,.1,.25,-.2,tail):
            d = m.depth+h
            uv,method,bound,_ = trial.project(d)
            seq.append(uv)
            methods.append(method)
        histories.append(np.array(seq))
        assert methods[0]=="direct_start"
    assert np.array_equal(histories[0][:-1],histories[1][:-1])
    out["prefix_difference"] = float(abs(histories[0][:-1]-histories[1][:-1]).max())
    out["new_mesh"] = methods
    return out

def compare(root,sample=None,factor=2):
    m,f,grid,obs,_,_,support = load_inputs(root,"20261230T2100Z")
    net,_,unit,_ = boundary(m,f)
    added = obs-correct.tidal_mean(net,3600/support["step_s"])
    z = f["level"]
    rec = Recovery(m)
    meters = {k:v["node"] for k,v in sites(m,unit,added).items() if k in SITES}
    measured = {k:observations_at(root.parent/"meters219",k,grid) for k in meters}
    n = len(z) if sample is None else sample
    report = dict(tests=checks(factor), length=n, modes={})
    modes = [("reference",0.), ("one_percent",.01), ("half_percent",.005)]
    for label,tol in modes:
        start = time.process_time()
        trial = Causal(rec,tolerance=tol,capacity=12 if tol else 0,factor=factor)
        change = np.empty((2,n,len(m.x)),np.float32)
        paths = {}
        pressure = []
        bounds = []
        for i in range(n):
            d = m.depth+z[i]
            uv,method,bound,phi = trial.project(d)
            paths[method] = paths.get(method,0)+1
            bounds.append(bound)
            change[:,i] = added[i]*uv
            pressure.append(phi)
        record = dict(cpu_s=time.process_time()-start,rank=trial.V.shape[1],paths=paths,max_bound=max(bounds))
        if tol==0:
            exact = change.copy()
            truth = pressure
        rel = []
        p = rec.potential
        for i,guess in enumerate(pressure):
            if guess is None or bounds[i]==0:
                continue
            h = (m.depth+z[i])[p.tri].mean(1)
            grad = lambda psi: np.einsum("ti,tij->tj",psi[p.tri],p.gradient)
            energy = lambda psi: (h*p.area) @ (grad(psi)**2).sum(1)
            err = np.sqrt(energy(guess-truth[i])/energy(truth[i]))
            assert err<=bounds[i]+1e-8
            rel.append(err)
        record["energy_error"] = summaries(rel) if rel else {}
        record["max_energy_error"] = max(rel) if rel else 0.
        err = np.hypot(*(change-exact))*100
        box = (m.lon > -122.56)&(m.lon < -122.225)&(m.lat > 37.93)&(m.lat < 38.25)
        record["errors"] = {}
        for name,k in dict(all=np.ones(len(m.x),bool),deep=box&(m.depth>=8),shoal=box&(m.depth<3)).items():
            record["errors"][name] = dict(rms_cm_s=float(np.sqrt(np.mean(err[:,k]**2))),
                                           peak_cm_s=float(err[:,k].max()))
        record["meters"] = {}
        for station,j in meters.items():
            vec = 100*(change[:,:,j]+np.array([f["u"][:n,j],f["v"][:n,j]])).T
            y = measured[station][:n]
            k = np.isfinite(y).all(1)
            if k.any():
                record["meters"][station] = score(vec,y,k)
        errs = []
        for i in range(n):
            q = edge_flux(m,rec.en,*change[:,i],z[i])
            errs.append([-q[rec.trace.join].sum(),q[rec.trace.sea].sum()])
        error = abs(np.asarray(errs).T-added[:n])
        record["peak_flux_error"] = error.max(axis=1).tolist()
        record["failed"] = (error>.01+2e-6*abs(added[:n])).sum(1).tolist()
        print(label,record["cpu_s"],paths,record["rank"],record["max_energy_error"],flush=True)
        report["modes"][label] = record
    return report


if __name__=="__main__":
    root,dest = map(Path,sys.argv[1:3])
    out = compare(root,factor=int(sys.argv[3]) if len(sys.argv)>3 else 2)
    with dest.open("x") as fp:
        json.dump(out,fp,indent=2,allow_nan=False)
        fp.write("\n")
