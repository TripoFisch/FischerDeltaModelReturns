"""Divergence-free flux transport on the two registered laboratory records."""
from pathlib import Path
from contextlib import chdir
import ctypes
import sys
import json
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from wake import timing


OLD = Path("../wake-transport")
with chdir(OLD):
    import flow
lib = ctypes.CDLL(str(Path("flux.so").resolve()))
transport = lib.transport
fp,ip = flow.fp,flow.ip
transport.argtypes = [ctypes.c_int]*6+[ctypes.c_double]*5+[fp,fp,ip,fp,fp,fp]
transport.restype = ctypes.c_int
MODES = ("common","full","lateral","slab","combined")
KEYS = ("peak","inner","top","volume","transport","vertical","mean","cfl",
        "open_volume","open_momentum","pressure","traction")


def project(use,spacing,v):
    # Each interior face is oriented positively. An exterior normal points out.
    slot = np.full(use.shape,-1)
    slot[use] = np.arange(use.sum())
    faces = []
    for axis in [0,1]:
        grid = np.moveaxis(slot,axis,0)
        l,r = grid[:-1],grid[1:]
        keep = (l>=0)&(r>=0)
        faces.extend((a,b,axis,1) for a,b in zip(l[keep],r[keep]))
        for row,sgn in [(grid[0],-1),(grid[-1],1)]:
            faces.extend((a,-1,axis,sgn) for a in row if a>=0)
    faces = np.array(faces,np.int32)
    a,b,axis,sgn = faces.T
    k = np.arange(len(a))
    use_b = b>=0
    D = coo_matrix((np.r_[np.ones(len(a)),-np.ones(use_b.sum())],
                   (np.r_[a,b[use_b]],np.r_[k,k[use_b]])),shape=(use.sum(),len(a))).tocsc()
    solve = splu((D@D.T).tocsc()).solve
    face = .5*sgn*(v[:,a,axis]+v[:,np.where(use_b,b,a),axis])/spacing
    raw = D@face.T
    correction = D.T@solve(raw)
    projected = face-correction.T
    err = abs(D@projected.T).max()
    assert err<1.e-10 and np.isfinite(projected).all()
    # Orthogonality tests the least-change construction at each frame.
    ortho = abs((correction.T*projected).mean(1)).max()
    assert ortho<1.e-10
    info = dict(columns=int(use.sum()),edges=len(a),open=int((~use_b).sum()),
                rms_before=np.sqrt(np.mean(raw**2)),max_after=err,orthogonality=ortho,
                raw_speed=spacing*np.sqrt(np.mean(face**2)),
                speed_change=spacing*np.sqrt(np.mean(correction**2)))
    return (faces,np.ascontiguousarray(projected)),info


def model(name,v,grid,h,z,dt,nu,dx,dy,sub,limit,m=24):
    assert np.isclose(dx,dy,atol=1.e-12,rtol=0)
    faces,flux = grid
    dz = h/m
    sample = np.zeros((len(z),m))
    a = z/dz-.5
    for i,j in enumerate(a.astype(int)):
        assert 0<=j<m-1
        sample[i,j:j+2] = (1-a[i]+j,a[i]-j)
    wt = np.stack([sample.mean(0),sample[:len(z)//2].mean(0)])
    assert np.allclose(wt.sum(1),1.)
    out = np.empty(v.shape,dtype=float)
    audit = np.zeros(12)
    rc = transport(MODES.index(name),len(v),v.shape[1],m,sub,len(faces),dt,dz,nu,dx,limit,
                   np.ascontiguousarray(v,float),wt,faces,flux,out,audit)
    if rc==4:
        return None,dict(peak=audit[0],failed_frame=int(audit[1]))
    assert rc==0 and np.isfinite(out).all(),(name,rc)
    assert audit[2:7].max()<1.e-10 and audit[7]<=.8000001,(name,audit)
    return out,dict(zip(KEYS,audit.tolist()))


def check():
    q = np.linspace(0,4*np.pi,54)[:,None]
    args = dict(h=.023,z=np.linspace(.003,.0195,12),dt=2.,nu=1.e-6,dx=.006,dy=.006)
    use = np.ones((5,6),bool)
    v = np.broadcast_to(.01*np.stack([np.sin(q),np.cos(q)],axis=-1),(len(q),use.sum(),2))
    ref,_ = flow.predict("fixed",v,use,**args)
    grid,info = project(use,.006,v)
    report = {}
    for law in MODES:
        p,a = model(law,v,grid,sub=4,limit=.1,**args)
        report[law] = dict(constant=abs(p-ref).max())
        assert abs(p-ref).max()<1.e-12
    # A spatially constant flow is incompatible with an impermeable island.
    use[2,2] = False
    x,y = np.where(use)
    v = .01*np.stack([np.sin(q+x[None,:]*.1),np.cos(q-y[None,:]*.2)],axis=-1)
    grid,info = project(use,.006,v)
    idx = np.full(use.shape,-1)
    idx[use] = np.arange(use.sum())
    order = idx.T[use.T]
    turned = v[:,order,::-1]
    grid2,_ = project(use.T,.006,turned)
    for law in MODES:
        p,a = model(law,v,grid,sub=4,limit=.1,**args)
        r,_ = model(law,turned,grid2,sub=4,limit=.1,**args)
        report[law].update(swap=abs(r-p[:,order,::-1]).max(),**a)
        assert report[law]["swap"]<1.e-12
    Path("invariants.json").write_text(json.dumps(report,indent=2)+"\n")


def run(run,sub):
    prefix = f"r{run}-s{sub}"
    store = Path(prefix)
    store.mkdir(exist_ok=True)
    with chdir(OLD):
        params,geom,use,zones,v,obs = flow.read(run)
    t = params["n"]
    grid,info = project(use,geom["dx"],v)
    records = {}
    models = {}
    for law in MODES:
        p,a = model(law,v,grid,sub=sub,limit=10*params["scale"],**geom)
        records[law] = a
        print(prefix,law,a["peak"],flush=True)
        if p is not None:
            models[law] = p[:,:,0].copy()
            np.save(store/(law+".npy"),models[law])
    Path(prefix+"-balance.json").write_text(json.dumps(dict(grid=info,records=records),indent=2)+"\n")
    u = v[t:,:,0]
    b = obs[t:,:,0]
    rows = []
    for zone,mask in zones.items():
        for k,p in models.items():
            s = p[t:,mask]
            a = u[:,mask]
            y = b[:,mask]
            for cut in (.02,.05,.1):
                actual = abs(y)-abs(a)>=params["scale"]*cut
                called = abs(s)-abs(a)>=params["scale"]*cut
                hit = actual&called&(s*y>0)
                rows.append(dict(run=run,steps=sub,zone=zone,law=k,cut=cut,n=s.size,
                                 actual=int(actual.sum()),hits=int(hit.sum()),
                                 false=int((called&~hit).sum()),rms=float(np.sqrt(np.mean((s-y)**2)))))
    tab = pd.DataFrame(rows)
    tab.to_csv(prefix+"-scores.csv",index=False,float_format="%.10g")
    print(tab.query('cut==.05 and zone in ["near","far"]').round(7).to_string(index=False),flush=True)
    with chdir(store):
        timing({k:zones[k] for k in ("near","far")},v[:,:,0],obs[:,:,0],models,t,geom["dt"],params["period"])
    Path(prefix+"-turns.csv").write_bytes((store/"wake-turns.csv").read_bytes())



if __name__=="__main__":
    if sys.argv[1]=="check":
        check()
    else:
        run(int(sys.argv[1]),int(sys.argv[2]))
