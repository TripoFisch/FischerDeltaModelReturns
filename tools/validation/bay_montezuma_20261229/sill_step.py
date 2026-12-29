"""Numerical controls for branches in the Sturgeon 2D block. No fitted boundary."""
from collections import Counter,deque
import json
import resource
import sys
import time

import fdmr_py
import numpy as np
from sill_grid import FOLDER as ORIGINAL,mesh,N,DATA,FLOW,sha,MC

OUTPUT=MC/"sill"/"step"
TESTS=("A1","short","shorter","expansion","full","partial","divider","reverse","mirror")
PLACES=(2.,4.,6.,8.,10.,12.)
STEPS=(120,240,480,720,960)


def config(key,dx=.1):
    mirror=key in ("reverse","mirror")
    g,active,x,y,z=mesh("A1",dx,.1,True,False,mirror)
    nx,ny=g[:2]
    if key in ("full","partial","reverse"):active[:]=True
    if key in ("expansion","full","partial","reverse"):z[active]=0.
    if key=="divider":z[active&(x<7.95)]=0.
    i=np.arange(nx)[None,:]
    inlet=(i==0)&((y>=1.) if key=="partial" else active)
    out=(i==nx-1)&active
    compartments=[(inlet,0),(out&(y>=1),1),(out&(y<1),1)]
    faces=[(j,[(int(a),d) for a in np.flatnonzero(site)],[]) for j,(site,d) in enumerate(compartments)]
    assert [len(v[1]) for v in faces]==[26 if key in ("full","reverse") else 16,16,10]
    block=(*g[:3],z.ravel().tolist(),g[4],faces,*g[6:])
    if key in ("A1","short","shorter","mirror"):
        np.testing.assert_equal(block[3],g[3])
        assert faces==g[5]
    return block,active,x,y,z,mirror


def run(key,scheme):
    dx=.1
    block,active,x,y,z,mirror=config(key,dx)
    q,h=FLOW["1"]
    dt={"short":.025,"shorter":.0125}.get(key,.1)
    kmax=round(1/dt)
    end=kmax*STEPS[-1]
    ramp=np.minimum(1.,np.arange(1,end+1)/(30*kmax))
    channels=([h]*3,[],[[h]])
    bc=[(k,[h]*end) for k in (1,2)]
    before=time.process_time()
    sv=fdmr_py.SaintVenant(3,[],[],[],[block],channels,dt,end,.7,1.e-9,bc,
               [(0,(q*ramp).tolist())],[],flooded_scheme=scheme)
    cells,link,breach=sv.block_layout(0)
    np.testing.assert_array_equal(sorted(cells),np.flatnonzero(active))
    X,Y,Z=[v.ravel()[cells] for v in (x,y,z)]
    approach=(X>=2)&(X<4)
    a,b=np.array(link).T
    L=len(link)
    bid=np.array([k for k,c,s in breach])
    sign=np.array([s for k,c,s in breach])
    E=np.array([c for k,c,s in breach])
    outlet=(bid>0)&(Y[E]<.9)
    transverse=(Y[a]-.9)*(Y[b]-.9)<0
    orient=1. if mirror else -1.
    face_side=[]
    for k,zlim in enumerate([X[a]<4,(X[a]>=4)&(X[a]<7.95),X[a]>=7.95]):
        ids=np.flatnonzero(transverse&zlim)
        if k==1:assert len(ids)==39
        face_side.append(ids)
    cuts=[]
    for x0 in PLACES:
        if x0<12:
            f=np.flatnonzero((X[a]<x0)&(X[b]>x0))
            idx=b[f]
        else:
            f=L+np.flatnonzero(bid>0)
            idx=E[bid>0]
        assert len(f)>0
        cuts.append((f,idx))
    r=dict(case=key,scheme=scheme,step=dt,dx=dx,active=len(cells),source=sha(DATA),
           pressure_m=h,in_m3s=q,sections=list(PLACES),windows={})
    v,F=sv.block_water(0)
    v=np.array(v)
    np.testing.assert_allclose(v,np.maximum(0,h-Z)*dx**2,rtol=1e-10,atol=1.e-14)
    v0=v.sum()
    F=np.array(F)
    assert np.max(abs(F))<1e-12
    nsteps=Counter()
    peak=0.
    closure=0.
    throughput=0.
    history=deque(maxlen=20)
    for sec in range(1,STEPS[-1]+1):
        for k in range(kmax):
            try:nsteps[sv.step([],[])]+=1
            except ValueError as err:
                return dict(**r,status="failure",time=sec,reason=str(err))
            peak=max(peak,*[abs(a-h) for a in sv.node_levels()[1:]])
        vol,now=sv.block_water(0)
        v=np.array(vol)
        p=np.array(now)
        assert np.isfinite(v).all() and np.isfinite(p).all() and v.min()>=-1e-10
        hcell=v/dx**2
        d=p-F
        F=p
        total=np.dot(p[L:],sign)
        closure=max(closure,abs(v.sum()-v0-total))
        boundary=d[L:]*sign
        throughput+=np.sum(abs(boundary))
        inflow,main,side=np.bincount(bid,weights=boundary,minlength=3)
        branch=[orient*d[ids].sum() for ids in face_side]
        levels=[]
        speed=[]
        for f,j in cuts:
            wet=hcell[j]>.001
            vel=d[f[wet]]/hcell[j[wet]]/dx
            # Right boundary flux points east in the original and
            # transversely mirrored configurations alike.
            speed.append([float(vel.mean()),float(np.ptp(vel)),float(vel.min()),float(vel.max())])
            j=j[wet]
            head=Z[j]+hcell[j]
            inner=Y[j]<.9
            lateral=float(np.mean(head[inner])-np.mean(head[~inner])) if inner.any() and not inner.all() else 0.
            levels.append([head.mean(),np.ptp(head),lateral])
        history.append((np.array([inflow,-main,-side,*branch,-boundary[outlet].sum()]),levels,speed,
                        np.mean(Z[approach]+hcell[approach])))
        if sec%10==0 and (time.process_time()-before>800 or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>195000):
            return dict(**r,status="resource",time=sec)
        if sec not in STEPS:continue
        rates=np.array([w[0] for w in history])
        means=rates.mean(axis=0)
        denom=means[1]+means[2]
        if denom<=0:return dict(**r,status="nonpositive",time=sec)
        swing=np.ptp(rates[:,2]/rates[:,1:3].sum(axis=1))
        head=np.array([w[3] for w in history])
        mean=means[2]/denom
        mismatch=max(abs(means[0]/q-1),abs(denom/q-1))
        steps=dict(nsteps)
        steady=bool(swing<.002 and mismatch<.001 and np.ptp(head)<.0001)
        sane=bool(closure/throughput<1.e-6 and peak<1.e-8 and rates[:,1:3].min()>0)
        r["windows"][str(sec)]=dict(share=mean,side09=means[6]/denom,rate=means,seconds=rates,
                  head=head,panels=np.mean([w[1] for w in history],axis=0),
                  speed=np.mean([w[2] for w in history],axis=0),stages=peak,
                  max_velocity_spread=max(max(t[1] for t in w[2]) for w in history),
                  imbalance=mismatch,closure=closure/throughput,swing=swing,steady=steady,valid=sane,
                  steps=steps,elapsed=time.process_time()-before)
    return dict(**r,status="completed")


def run_once(key,scheme):
    assert key in TESTS and scheme in ("explicit","semi-implicit")
    OUTPUT.mkdir(parents=True,exist_ok=True)
    target=OUTPUT/(key+"-"+scheme+".json")
    if target.exists():
        r=json.loads(target.read_bytes())
        assert r["case"]==key and r["scheme"]==scheme and r["source"]==sha(DATA)
        return
    if key=="shorter":
        refs=[json.loads((OUTPUT/("short-"+s+".json")).read_bytes()) for s in ("explicit","semi-implicit")]
        if any(r["status"]!="completed" for r in refs):return
        if abs(refs[0]["windows"]["960"]["share"]-refs[1]["windows"]["960"]["share"])>.005:
            print("shorter step not admitted",flush=True)
            return
    r=run(key,scheme)
    target.write_text(json.dumps(r,allow_nan=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item()))
    print(key,scheme,r["status"],[round(x["share"]*100,4) for x in r["windows"].values()],flush=True)


if __name__=="__main__":
    for key in sys.argv[1:]:
        for method in ("semi-implicit","explicit"):
            run_once(key,method)
