"""Closed transport correction inside the surveyed triangles occupied by PORTS instruments."""
from __future__ import annotations

from contextlib import ExitStack
import json
from pathlib import Path
import sys

import numpy as np
from rasterio.warp import transform

import column
from fdmr_plugins.fvcom.historical import HistoricalOutflow
from profiles import SITES
from qdiag import boundary,correct,load_inputs
from sections import Survey,MSL,stats
from wind import uncertainty


def quadrature(n):
    x,w=np.polynomial.legendre.leggauss(n)
    x=(x+1)*.5
    w=w*.5
    p,q=np.meshgrid(x,x)
    jac=2*(1-p)*np.outer(w,w)
    return np.stack([(1-p)*(1-q),p,(1-p)*q],axis=-1).reshape(-1,3),jac.ravel()


def basis(lam,xy,degree):
    """Clockwise rotated gradients, with gradients computed in physical metres."""
    g=np.linalg.inv(np.c_[np.ones(3),xy])[1:].T
    cols=[]
    for i in range(degree+1):
        for j in range(degree+1-i):
            exponents=np.array([1,i+1,j+1])
            grad=np.zeros((len(lam),2))
            for r,p in enumerate(exponents):
                e=exponents.copy()
                e[r]-=1
                grad+=(p*np.prod(lam**e,axis=1))[:,None]*g[r]
            cols.append(grad[:,::-1]*np.array([1.,-1.]))
    return np.stack(cols,axis=1)


def normals(xy,degree):
    """Evaluate unit normal flux on every edge, including corners."""
    rows=[]
    for i in range(3):
        j=(i+1)%3
        lam=np.zeros((13,3))
        lam[:,i]=np.linspace(0,1,len(lam))
        lam[:,j]=1-lam[:,i]
        t=xy[i]-xy[j]
        normal=np.array([t[1],-t[0]])/np.linalg.norm(t)
        rows.append(basis(lam,xy,degree)@normal)
    return np.vstack(rows)


def project(lam,weight,xy,z,bed,degree):
    """Cache the constrained response to the nine products of nodal shape functions."""
    h=lam@z
    valid=np.isfinite(bed)
    ratio=np.sqrt(np.maximum(0.,bed[valid]/h[valid]))
    scale=np.average(ratio,weights=(h*weight)[valid])
    perturb=np.zeros_like(h)
    perturb[valid]=ratio/scale-1.
    r=basis(lam,xy,degree)
    gram=np.einsum("nkd,nld,n->kl",r,r,weight/h,optimize=True)
    rhs=np.einsum("nkd,n,ni,nj->kijd",r,perturb*weight/h,lam,lam,optimize=True)
    op=np.linalg.solve(gram,rhs.reshape(len(gram),-1))
    mean=np.einsum("nkd,n->dk",r,weight)
    return op,mean,normals(xy,degree)


def patch(m,meta):
    x,y=meta["station"]
    scale=np.array([111120*np.cos(np.radians(y)),111120])
    points=(np.c_[m.lon,m.lat].astype(float)-np.array([x,y]))*scale
    theta=np.deg2rad(meta["axis_degrees"])
    target=meta["centre_range_m"]*meta["sign"]*np.array([-np.cos(theta),np.sin(theta)])
    result=[]
    for label,at in [("bin",target),("pier",np.zeros(2))]:
        if label=="pier" and not meta["centre_range_m"]:
            continue
        all_xy=points[m.tri]-at
        a,b,c=all_xy.transpose(1,0,2)
        def det(s,t):
            return s[:,0]*t[:,1]-s[:,1]*t[:,0]
        d=det(b-a,c-a)
        nz=abs(d)>1.e-9
        coordinates=np.c_[det(b,c),det(c,a),det(a,b)]/np.where(nz,d,1.)[:,None]
        take=np.flatnonzero(nz&(coordinates.min(1)>=0.))
        if len(take)!=1:
            raise ValueError("unsupported or ambiguous instrument position")
        k=take[0]
        result.append((label,m.tri[k],all_xy[k],coordinates[k]))
    return result


def survey(atlas,m,nodes,lam,weights):
    lon,lat=(lam@np.c_[m.lon,m.lat][nodes]).T
    x,y=np.array(transform("EPSG:4326","EPSG:26910",lon.tolist(),lat.tolist()))
    out=np.full((len(lam),3),np.nan)
    for tile in atlas.tiles.values():
        a,b,c,d=tile.bounds
        use=np.flatnonzero((x>=a)&(x<c)&(y>b)&(y<=d)&~np.isfinite(out[:,0]))
        if len(use):
            out[use]=np.array(list(tile.sample(zip(x[use],y[use]))))
    z=MSL-out[:,0]
    valid=np.isfinite(z)
    report=dict(finite_fraction=float(weights[valid].sum()),
                dry_fraction=float(weights[z<=0].sum()),
                zero_contributor_fraction=float(weights[out[:,2]==0].sum()),
                uncertain_or_missing_fraction=float(weights[~np.isfinite(out[:,1])].sum()),
                depth_m=stats(z),depth_uncertainty_m=stats(out[:,1]))
    return z,report


def manufactured():
    xy=np.array([[-220.,-109.],[110.,-11.],[0.,193.]])
    lam,w=quadrature(32)
    z=np.array([5.,7.,13.])
    offset=.001
    transform=np.linalg.inv(np.c_[np.ones(3),xy])[1:]
    centre=np.array([[.2,.6,.2]])
    for degree in (0,2):
        def axis(i):
            change=offset*transform[i]
            return (basis(centre+change,xy,degree)-basis(centre-change,xy,degree))/(2*offset)
        assert abs(axis(0)[:,:,0]+axis(1)[:,:,1]).max()<1.e-11
        op,mean,flux=project(lam,w,xy,z,lam@z,degree)
        assert abs(op).max()<1.e-10
        assert abs(normals(xy,degree)).max()<1.e-14 and abs(mean).max()<1.e-14
        op,mean,flux=project(lam,w,xy,np.full(3,6.),np.full(len(lam),4.),degree)
        assert abs(op).max()<1.e-10
    return True

def compress(m,fields,index,step,vertices):
    net,_,_,_=boundary(m,fields)
    ratio=index-correct.tidal_mean(net,3600/step)
    solver=HistoricalOutflow(m,m.edges["delta"],m.edges["coast"])
    adjustment=np.empty((len(ratio),len(vertices),2))
    for i,level in enumerate(fields["level"]):
        adjustment[i]=solver.velocity(level,ratio[i])[:,vertices].T
    raw=np.stack([fields[k][:,vertices] for k in ("u","v")],axis=2).astype(float)
    return dict(raw=raw,sturgeon=raw+adjustment)


def evaluate(atlas,m,columns,fields,cache,site,meta,case,vertices):
    label,nodes,xy,at=case
    ix=np.searchsorted(vertices,nodes)
    assert (vertices[ix]==nodes).all()
    z=m.depth[nodes].astype(float)
    h=z+fields["level"][:,nodes].astype(float)
    trial=dict(nodes=nodes.tolist(),weights=at.tolist(),depth_m=z.tolist(),
               min_water_column_m=float(h.min()),survey={},results={})
    if h.min()<=0:
        trial["unsupported"]="dry vertex"
        return trial
    primary=int(meta["realtime"])-1
    measurement=cache[site+"_measured"][:,primary]
    eta=column.anomaly(cache[site+"_level"])
    depth=meta["deployment"]["measured_depth"]+eta
    y=column.sigma(meta,depth)[:,primary:primary+1]
    factor=column.analytic(np.ones_like(measurement),depth,y,.001)[:,0]
    periods=column.groups(cache[site+"_sturgeon"],column.reference(meta))
    methods={key:{} for key in columns}
    for origin,u in columns.items():
        methods[origin]["nearest"]=cache[site+"_"+origin]
        methods[origin]["p1"]=np.einsum("ntd,t->nd",u[:,ix],at)
    for size in (32,64):
        lam,weight=quadrature(size)
        bed,details=survey(atlas,m,nodes,lam,weight)
        trial["survey"][str(size)]=details
        if details["finite_fraction"]<.95:
            continue
        for degree in (0,2):
            key=f"n{size}_p{degree}"
            op,mean,flux=project(lam,weight,xy,z,bed,degree)
            value=basis(at[None,:],xy,degree)[0]
            for origin,u in columns.items():
                products=(h[:,:,None,None]*u[:,None,ix,:]).reshape(len(h),-1)
                coefficients=products@op.T
                change=coefficients@value
                residual=float(max(abs(coefficients@mean.T).max(),abs(coefficients@flux.T).max()))
                trial["max_transport_residual"]=max(trial.get("max_transport_residual",0.),residual)
                if residual>=1.e-9:
                    raise ArithmeticError("closed correction")
                methods[origin][key]=methods[origin]["p1"]+change/(h@at)[:,None]
    errors={}
    for origin,results in methods.items():
        scores=trial["results"][origin]={}
        errors[origin]={}
        for name,velocity in results.items():
            for tag,vel in ((name,velocity),(name+"_log",velocity*factor)):
                scores[tag]={p:column.velocity_score(vel[t],measurement[t]) for p,t in periods.items()}
                errors[origin][tag]=((100*(vel-measurement))**2).sum(1)
    trial["paired"]={}
    for k,a in errors["sturgeon"].items():
        suffix="_log" if k.endswith("_log") else ""
        controls={"nearest":errors["sturgeon"]["nearest"+suffix],"source":errors["raw"][k],
                  "linear":errors["sturgeon"]["p1"+suffix]}
        trial["paired"][k]={name:uncertainty(a,b,periods["all"]) for name,b in controls.items()}
    print(site,label,trial.get("max_transport_residual"),flush=True)
    return trial


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    folder=root.parent/"layers219"
    info=json.loads((dest.parent/"flowpack.json").read_bytes())
    geo=json.loads((dest.parent/"sections.json").read_bytes())
    assert manufactured()
    m,f,grid,index,_,_,support=load_inputs(root,"20261230T2100Z")
    cases={site:patch(m,geo["sections"][site]["1"]) for site in SITES}
    vertices=np.unique(np.concatenate([c[1] for seq in cases.values() for c in seq]))
    columns=compress(m,f,index,support["step_s"],vertices)
    report={}
    with np.load(folder/"vectors.npz") as cache,ExitStack() as stack:
        assert np.array_equal(grid,cache["grid"])
        atlas=Survey(folder,geo["provenance"],stack)
        for k,seq in cases.items():
            report[k]={c[0]:evaluate(atlas,m,columns,f,cache,k,info[k],c,vertices) for c in seq}
    encoded=json.dumps(report,indent=2,allow_nan=False)
    with dest.open("x") as fp:
        fp.write(encoded+"\n")
