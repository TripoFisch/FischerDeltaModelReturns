"""Run the channel-frame and physical flume checks on column means only."""
from pathlib import Path
from contextlib import chdir
import ctypes
import hashlib
import json
import sys
import numpy as np
from netCDF4 import Dataset
import pandas as pd
from get_second import FILE as SECOND
from wake_source import FILE
from wake import drag,diffuse,timing


OLD = Path("../current-transfer")
MODES = ("fixed","perturbation","bulk","resolved","linear","return","fluctuation","both")
NAMES = ("cfl","horizontal_error","vertical_error","mean_error","divergence",
         "pressure","traction","peak","steps","top","divergence_max")
lib = ctypes.CDLL(str(Path("coupled.so").resolve()))
advance = lib.advance
fp = np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
ip = np.ctypeslib.ndpointer(dtype=np.int32,flags="C_CONTIGUOUS")
advance.argtypes = [ctypes.c_int]*6+[ctypes.c_double]*2+[fp,fp,ip,fp,fp,fp]
advance.restype = ctypes.c_int


def source(run):
    name,seal = (OLD/FILE,OLD/"wake-source.json") if run==24 else (SECOND,Path("run21-source.json"))
    with name.open("rb") as fp:
        assert hashlib.file_digest(fp,"sha256").hexdigest()==json.loads(seal.read_text())["sha256"]
    return name


def scan():
    with Dataset(source(21)) as d:
        t = np.asarray(d["time"][:],int)
    gaps = (np.flatnonzero(np.diff(t)!=1)+1).tolist()
    clock = dict(records=len(t),first=int(t[0]),last=int(t[-1]),regular=not gaps,
                 gap_endpoints=[[int(t[i-1]),int(t[i])] for i in gaps])
    assert clock["gap_endpoints"]==[[14,16],[40,42]]
    Path("run21-clock.json").write_text(json.dumps(clock,indent=2)+"\n")


def read(run):
    with Dataset(source(run)) as d:
        h,period,scale = map(float,(d.h,d.T,d.U0_bl))
        nu = float(scale*d.D/d.Re_D)
        t = np.asarray(d["time"][:],float)
        begin = 0 if run==24 else int(np.searchsorted(t,42))
        at = len(t)//2 if run==24 else int(np.searchsorted(t,344))
        n = at-begin
        dt = float(t[-1]-t[-2])
        assert t[at]==(342 if run==24 else 344) and np.all(np.diff(t[begin:])==dt)
        x,y,z,w = (np.asarray(d[k][:].filled(np.nan),float)
                   for k in ("xn","yn","z","velocity_weight"))
        assert (np.diff(z)>0).all() and len(z)==12
        assert np.allclose(d["zn"][:],z/h) and np.allclose(np.diff(z),d.dz)
        assert all(d[k].units=="m/s" for k in ("U","V"))
        r = np.hypot(x[:,None],y[None,:])
        use = r>.5
        fields,truth = [],[]
        for axis in ("U","V"):
            a = d[axis][begin:].filled(np.nan).astype(float)
            use &= np.isfinite(a).all(axis=(0,3))
            f,g = a[:,:,:,:6].mean(3),a[:,:,:,6:].mean(3)
            fields.append((f+g)*.5)
            truth.append((f-g)*.5)
            del a
        geom = dict(h=h,z=z,dt=dt,nu=nu,dx=float(d.dx),dy=float(d.dy))
        props = dict(run=run,columns=int(use.sum()),fluid=int((r>.5).sum()),n=n,
                     frames=len(t)-begin,first=int(t[begin]),target=int(t[at]),
                     period=period,scale=scale,diameter=float(d.D),**{k:v for k,v in geom.items() if k!="z"})
    v = np.stack([s[:,use] for s in fields],axis=-1)
    obs = np.stack([s[:,use] for s in truth],axis=-1)
    zones = dict(near=r[use]<=1.5,far=r[use]>1.5)
    zones.update({k+"_high":m&(w[use]>=.9) for k,m in list(zones.items())})
    return props,geom,use,zones,v,obs


def mesh(use,dx,dy):
    # Only a pair of adjacent, observed wet columns has a transporting face.
    slot = np.full(use.shape,-1)
    slot[use] = np.arange(use.sum())
    faces = []
    for axis in [0,1]:
        x = np.moveaxis(slot,axis,0)
        a,b = x[:-1],x[1:]
        good = (a>=0)&(b>=0)
        faces.extend(zip(a[good],b[good],np.full(good.sum(),axis)))
    f = np.array(faces,np.int32).reshape(-1,3)
    return f,1/np.where(f[:,2]==0,dx,dy)


def predict(law,v,use,h,z,dt,nu,dx,dy,sub=4,m=24,limit=0.):
    assert v.shape[1:]==(use.sum(),2)
    faces,spacing = mesh(use,dx,dy)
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
    audit[11] = limit
    rc = advance(MODES.index(law),len(v),v.shape[1],m,sub,len(faces),dt,nu/dz**2,
                 np.ascontiguousarray(v,float),wt,faces,spacing,out,audit)
    if rc==4:
        return None,dict(failed_frame=int(audit[8]),peak=audit[7],limit=limit,
                         top=audit[9],divergence_max=audit[10])
    assert rc==0 and audit[9]<1.e-12,(law,rc)
    assert np.isfinite(out).all() and audit[0]<=.8000001 and audit[1:4].max()<1e-12
    return out,dict(zip(NAMES,audit.tolist()))


def synthetic():
    use = np.ones((5,6),bool)
    use[2,2] = False
    x,y = np.where(use)
    q = np.linspace(0,4*np.pi,54)[:,None]
    v = .01*np.stack([np.sin(q+x[None,:]*.1),np.cos(q-y[None,:]*.2)],axis=-1)
    args = dict(h=.023,z=np.linspace(.003,.0195,12),dt=2.,nu=1.e-6,dx=.006,dy=.006)
    constant = np.broadcast_to(v[:,0:1],v.shape)
    ref,_ = predict("fixed",constant,use,**args)
    trials = {}
    for law in MODES:
        base,stats = predict(law,v,use,**args)
        flat,_ = predict(law,constant,use,**args)
        # Transpose the axes, exchanging both velocity components.
        ids = np.full(use.shape,-1)
        ids[use] = np.arange(use.sum())
        order = ids.T[use.T]
        rotated,_ = predict(law,v[:,order,::-1],use.T,**args)
        np.testing.assert_allclose(flat,ref,atol=1e-12,rtol=0)
        dif = abs(base[:,order,::-1]-rotated).max()
        assert dif<1.e-12
        trials[law] = dict(swap=dif,constant=abs(flat-ref).max(),**stats)
    Path("checks.json").write_text(json.dumps(trials,indent=2)+"\n")


def one(run,sub,supplement):
    params,geom,use,zones,v,obs = read(run)
    t = params["n"]
    prefix = f"r{run}-s{sub}"
    if supplement:
        prefix += "-vertical"
    store = Path(prefix)
    store.mkdir(exist_ok=True)
    stats = {}
    models = {"uniform":np.zeros_like(v[:,:,0]),"drag":drag(v[:,:,0],geom["h"],geom["dt"],False)}
    for law in (MODES[5:] if supplement else MODES[:5]):
        limit = params["scale"]*10 if supplement else 0.
        p,stats[law] = predict(law,v,use,sub=sub,limit=limit,**geom)
        if p is None:
            print(prefix,law,stats[law],flush=True)
            continue
        if law=="fixed":
            check,_ = diffuse(v[:,:,0],geom["z"],geom["h"],geom["dt"],geom["nu"],24,sub)
            assert abs(p[:,:,0]-check).max()<1e-12
        print(prefix,law,round(stats[law]["peak"],6),flush=True)
        models[law] = p[:,:,0]
        np.save(store/(law+".npy"),p)
    Path(prefix+"-audit.json").write_text(json.dumps(dict(input=params,records=stats),indent=2)+"\n")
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
        scan()
        synthetic()
    else:
        one(int(sys.argv[1]),int(sys.argv[2]),len(sys.argv)>3)
