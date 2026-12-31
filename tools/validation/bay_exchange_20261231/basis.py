"""Historical wet-pressure trial in a Galerkin space trained without measured currents."""
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

from check_meters import SITES, observations, score
from qdiag import (REGION, boundary, correct, edge_flux, exchange, load_inputs, sites,
                   stamp, summaries)
from recovery import Recovery, section_flux


class Reduced:
    """All-wet, connected mesh. The production solver handles changes in wet area."""
    def __init__(self, rec, levels):
        self.rec = rec
        p = rec.potential
        self.a, self.b = rec.trace.edges.T
        self.sea = np.unique(rec.sea)
        self.free = np.setdiff1d(np.arange(p.n),self.sea)
        phi = np.column_stack([self.snapshot(rec.m.depth+z) for z in levels])
        # Orthonormalize first in the still-water energy metric so that
        # neighboring snapshots do not make nearly dependent pressure modes.
        G = -np.einsum("tik,tij->tjk",phi[p.tri],p.gradient)
        h = rec.m.depth[p.tri].mean(1)
        H = np.einsum("tik,til,t->kl",G,G,p.area*h)
        eigvec, vec = np.linalg.eigh(H)
        keep = eigvec > 1e-12 * eigvec.max()
        transform = vec[:,keep] / np.sqrt(eigvec[keep])
        V = phi @ transform
        U = G @ transform
        self.count = V.shape[1]
        self.loads = V[rec.join].mean(axis=1)
        # Each triangle contributes its actual depth times a fixed small matrix.
        inner = np.einsum("tik,til,t->tkl",U,U,p.area)
        self.energy = np.ascontiguousarray(inner.reshape(len(U),-1))
        self.node = np.empty((2,p.n,self.count))
        for j in range(2):
            for k in range(self.count):
                val = np.repeat(p.area*U[:,j,k],3)
                self.node[j,:,k] = np.bincount(p.tri.ravel(),val,minlength=p.n) / p.node_area
        # Sea-node FEM reactions use their incident triangles alone.
        tr,local = np.where(np.isin(p.tri,self.sea))
        self.triangles = tr
        self.idx = p.tri[tr,local]
        self.reacts = np.einsum("tik,ti,t->tk",U[tr],p.gradient[tr,local],p.area[tr])

    def snapshot(self, depth):
        p,rec = self.rec.potential,self.rec
        if np.any(depth<=0):
            raise ValueError("a wet-only training snapshot contains a dry node")
        b = np.bincount(rec.join.ravel(),np.repeat(rec.inflow(depth)*.5,2),minlength=p.n)
        k = p.stiffness * depth[p.tri].mean(1)[:,None,None]
        K = coo_matrix((k.ravel(),(p.rows,p.cols)),shape=(p.n,p.n)).tocsr()
        phi = np.zeros(p.n)
        phi[self.free] = spsolve(K[self.free][:,self.free].tocsc(),b[self.free])
        if not np.isfinite(phi).all():
            raise ValueError("disconnected wet domain")
        return phi

    def mode(self,depth):
        rec,p = self.rec,self.rec.potential
        if np.any(depth<=0):
            raise ValueError("a changing wet graph requires the full solve")
        h = depth[p.tri].mean(1)
        wet = rec.inflow(depth)
        A = (h @ self.energy).reshape(self.count,self.count)
        weight = np.linalg.solve(A,wet @ self.loads)
        uv = self.node @ weight
        force = (self.reacts @ weight)*h[self.triangles]
        sea = np.bincount(self.idx,force,minlength=p.n)
        if np.any(sea < -1e-10) or sea.sum()<=0:
            raise ValueError("an open-water reaction points upstream")
        response = sea.sum()
        return rec.recover(uv,sea/response,depth),response


def training(rec,z,extended=False):
    train = z[:len(z)//2]
    inland = train[:,np.unique(rec.join)].mean(1)
    coast = train[:,np.unique(rec.sea)].mean(1)
    traces = [inland,coast,train.mean(1)]
    if extended:
        traces.append(inland-coast)
    frames = sorted({int(p) for record in traces for p in (record.argmin(),record.argmax())})
    return Reduced(rec,[0,*[train[j] for j in frames]]),frames


def uniform():
    n,m = 41,6
    x,y = np.meshgrid(np.arange(n)*50.,np.arange(m)*50.)
    idx = np.arange(n*m).reshape(m,n)
    l,r,b,a = (v.flatten() for v in (idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]))
    tri = np.vstack([np.c_[l,r,b],np.c_[b,a,l]])
    edges = {name:np.c_[idx[:-1,k],idx[1:,k]].tolist() for name,k in (("delta",0),("coast",-1))}
    mesh = SimpleNamespace(x=x.ravel(),y=y.ravel(),tri=tri,depth=np.full(n*m,4.),edges=edges)
    rec = Recovery(mesh)
    model = Reduced(rec,[0,-.8,1.6])
    out = {}
    for rise in (-1.,0.,1.5):
        d = mesh.depth+rise
        ref = 1. / (250*(4.+rise))
        fields = dict(trace=rec.mode(d,"trace"),transport=rec.mode(d,"trace")*4/(4+rise),
                      reduced=model.mode(d)[0],full=rec.mode(d,"full"))
        interior = (mesh.x>250)&(mesh.x<1750)
        out[str(rise)] = {k:float(np.max(abs(v[0,interior]/ref-1))) for k,v in fields.items()}
    return out

def observations_at(folder,station,times):
    data,_ = observations(folder,station)
    observed = np.full((len(times),2),np.nan)
    for i,t in enumerate(times):
        if t in data:
            observed[i]=data[t]
        elif t-180 in data and t+180 in data:
            observed[i]=(data[t-180]+data[t+180])*.5
    return observed


def compare(root):
    cfg = exchange.load(REGION)
    m,f,grid,obs,_,_,support = load_inputs(root,"20261230T2100Z")
    rec = Recovery(m)
    net,_,unit,_ = boundary(m,f)
    added = obs-correct.tidal_mean(net,3600/support["step_s"])
    z = f["level"]
    meters = {k:v["node"] for k,v in sites(m,unit,added).items() if k in SITES}
    measured = {k:observations_at(root.parent/"meters219",k,grid) for k in meters}
    box = (m.lon > -122.56)&(m.lon < -122.225)&(m.lat > 37.93)&(m.lat < 38.25)
    groups = dict(mesh=np.ones(len(m.x),bool),deep=box&(m.depth>=8),shoal=box&(m.depth<3))
    periods = dict(development=slice(0,len(grid)//2),validation=slice(len(grid)//2,None))
    out = dict(support=support,uniform=uniform(),methods={})
    for method in ("full","trace","transport","reduced","extended"):
        start = time.process_time()
        record = {}
        if method in ("reduced","extended"):
            model,frames = training(rec,z,method=="extended")
            record["training"] = dict(dimension=model.count,frames=[stamp(grid[i]) for i in frames])
        change = np.empty((2,*z.shape),np.float32)
        reactions = np.ones(len(grid))
        for i in range(len(z)):
            d = m.depth+z[i]
            if method in ("reduced","extended"):
                uv,reactions[i] = model.mode(d)
            elif method=="transport":
                uv = rec.recover(rec.steady*(m.depth/d),rec.reaction,d)
            else:
                uv = rec.mode(d,method)
            change[:,i] = uv*added[i]
        record["cpu_s"] = time.process_time()-start
        record["reaction"] = summaries(reactions)
        record["raw_response_range"] = [float(reactions.min()),float(reactions.max())]
        if method=="full":
            reference = change.copy()
        err = 100*np.hypot(*(change-reference))
        speed = np.hypot(*change)
        record["groups"] = {}
        for period,which in periods.items():
            report = {}
            for name,k in groups.items():
                delta = err[which][:,k]
                report[name] = dict(rms_cm_s=float(np.sqrt(np.mean(delta**2))),
                                    max_cm_s=float(delta.max()), peak_speed_m_s=float(speed[which][:,k].max()))
            for station,j in meters.items():
                vec = 100*(change[:,:,j]+np.array([f["u"][:,j],f["v"][:,j]])).T
                q = measured[station][which]
                valid = np.isfinite(q).all(1)
                report[station] = score(vec[which],q,valid)
            record["groups"][period] = report
        flux = section_flux(m,dict(u=change[0],v=change[1],level=z),cfg)
        record["sections"] = {k:summaries(v-added) for k,v in flux.items()}
        # Recreate the velocity increment at the precision of the field file.
        ends = []
        for i,h in enumerate(z):
            field = np.array([f["u"][i],f["v"][i]])
            inc = (field+change[:,i]).astype(float)-field
            q = edge_flux(m,rec.en,*inc,h)
            ends.append([-q[rec.trace.join].sum(),q[rec.trace.sea].sum()])
        miss = abs(np.array(ends).T-added)
        record["max_flux_error"] = np.max(miss,1).tolist()
        record["outside_tolerance"] = (miss>.01+2e-6*abs(added)).sum(1).tolist()
        print(method,round(record["cpu_s"],2),record["outside_tolerance"],flush=True)
        out["methods"][method] = record
    return out


if __name__=="__main__":
    root,dest = map(Path,sys.argv[1:3])
    result = compare(root)
    with dest.open("x") as fp:
        json.dump(result,fp,indent=2,allow_nan=False)
        fp.write("\n")
