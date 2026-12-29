"""Direct native flooded-block experiments in the reduced Dutch side inlet."""
from collections import Counter,deque
import json
import resource
import sys
import time

import fdmr_py
import numpy as np

from marsh import HERE,MC,sha
from sill_pressure import DATA,FLOW,N,RAMP,DESIGN

OBS=json.loads(DATA.read_bytes())["cases"]
FOLDER=MC/"sill"/"grid"
OPTIONS=dict(reference={},center={"crest_preserving":False},design={"design":True},
  sample={"still":True},mirror={"mirror":True},explicit={"scheme":"explicit"},
  fine={"resolution":2},lowcrest={"height":.092},shallow={"tail":.95},deep={"tail":1.05})
for name in ("center","design"):
    for tag in ("fine","lowcrest","shallow","deep"):
        OPTIONS[name+"_"+tag]={**OPTIONS[name],**OPTIONS[tag]}


def mesh(name,dx,height,crest_preserving,design,mirror):
    nx=round(12/dx)
    ny=round(2.6/dx)
    x,y=np.meshgrid((np.arange(nx)+.5)*dx,(np.arange(ny)+.5)*dx)
    # Reversing the physical transverse array, rather than changing
    # coordinate formulas, preserves exact reflection even at ties.
    if mirror:y=y[::-1]
    x=np.round(x,8)
    y=np.round(y,8)
    upper=x<4
    inlet=(~upper)&(x<7.95)
    active=~(upper&(y<1))
    rel=(x-4)/3.95
    rise=DESIGN[name[0]] if design else (1-OBS[name]["area_ratio"])*.1
    mid=rise+RAMP[name[0]]*(2*rel-1)
    z=np.where(inlet,mid,height)
    d=abs(y-.9)-(.5*dx if crest_preserving else 0.)
    bed=np.maximum(0,z-np.maximum(0,d-1/60)/2.5)
    bed[upper]=0.
    i=np.arange(nx)[None,:]
    bed[~active]=np.nan
    openings=[]
    for node,(mask,face) in enumerate(((i==0,0),((i==nx-1)&(y>=1),1),((i==nx-1)&(y<1),1))):
        nodes=np.flatnonzero(active&mask)
        openings.append((node,[(int(k),face) for k in nodes],[]))
    grid=(nx,ny,dx,bed.ravel().tolist(),[N]*bed.size,openings,(-1,-1),([],[],[]))
    return grid,active,x,y,bed


def trial(name,tag,scheme="semi-implicit",resolution=1,still=False,mirror=False,design=False,
          height=.1,tail=1.,crest_preserving=True):
    dx=.1/resolution
    dt=.1/resolution
    n=round(1/dt)
    q,h=FLOW[name[1]]
    surface=h*tail
    g,active,x,y,z=mesh(name,dx,height,crest_preserving,design,mirror)
    if still:q=0.
    dur=20 if still else 480
    ramp=np.minimum(1.,np.arange(1,n*dur+1)/(30*n))
    nodes=([surface]*3,[],[[surface]])
    tailstages=[(k,[surface]*(n*dur)) for k in (1,2)]
    started=time.process_time()
    r=dict(case=name,tag=tag,scheme=scheme,dt=dt,dx=dx,n=N,surface=surface,flow=q,
           crest_preserving=crest_preserving,design=design,mirror=mirror,still=still,
           source=sha(DATA),wall_m=height,approach_m=h)
    sv=fdmr_py.SaintVenant(3,[],[],[],[g],nodes,dt,n*dur,.7,1.e-9,tailstages,
         [(0,(q*ramp).tolist())],[],flooded_scheme=scheme)
    cells,links,breaches=sv.block_layout(0)
    np.testing.assert_array_equal(sorted(cells),np.flatnonzero(active))
    X,Y,Z=[a.ravel()[cells] for a in (x,y,z)]
    ridges=X>=7.95
    sill=(X>=4)&(X<7.95)
    crest=ridges&np.isclose(abs(Y-.9),dx/2)
    r["crest_surface"]=float(np.min(Z[crest]))
    approach=(X>=2)&(X<4)
    bid=np.array([b for b,k,s in breaches])
    sw=np.array([s for b,k,s in breaches])
    edge=np.array([k for b,k,s in breaches])
    secondary=(bid>0)&(Y[edge]<.90)
    left,right=np.array(links).T
    cross=((Y[left]-.9)*(Y[right]-.9)<0)
    # Positive signed flux into y < .9. Face signs always follow
    # the local grid direction, reversed when the mesh is mirrored.
    orient=1. if mirror else -1.
    ridge_cross=np.flatnonzero(cross&ridges[left])
    sill_cross=np.flatnonzero(cross&sill[left])
    assert len(ridge_cross)+len(sill_cross)==round(8/dx)

    def snapshot():
        v,p=sv.block_water(0)
        v=np.asarray(v)
        p=np.asarray(p)
        f=p[len(links):]*sw
        net=np.bincount(bid,weights=f,minlength=3)
        assert np.isfinite(v).all() and np.isfinite(p).all()
        heads=Z+v/(dx*dx)
        return v,heads,np.r_[net,orient*p[sill_cross].sum(),orient*p[ridge_cross].sum(),
                               -f[secondary].sum()]
    vol,stage,F=snapshot()
    reference=vol.copy()
    v0=vol.sum()
    r.update(cells=len(cells),initial=v0,initial_main_depth=float(np.mean(stage[approach])))
    assert np.max(abs(vol-np.maximum(0,surface-Z)*dx*dx))<1.e-9
    signed=0.
    peak=0.
    balance=0.
    dtot=0.
    count=Counter()
    history=deque(maxlen=20)
    for sec in range(1,dur+1):
        for k in range(n):
            try:
                count[sv.step([],[])]+=1
            except ValueError as exc:
                r.update(status="failed",failure=str(exc),at=sec-1+k/n)
                return r
            peak=max(peak,*[abs(a-surface) for a in sv.node_levels()[1:]])
        vol,stage,U=snapshot()
        transfer=U-F
        F=U
        if min(vol)<-1e-10:raise ValueError("negative water")
        signed+=np.sum(transfer[:3])
        balance=max(balance,abs(vol.sum()-v0-signed))
        dtot+=np.sum(np.abs(transfer[:3]))
        history.append((transfer,stage[approach].mean(),np.max(vol[crest])/dx**2))
        if time.process_time()-started>595 or resource.getrusage(resource.RUSAGE_SELF).ru_maxrss>190000:
            r.update(status="resource",at=sec)
            return r
        if not (sec==dur or sec==240):continue
        r.update(cont_max_m3=balance,time=sec,stages=peak,nsteps=dict(count),
                 cpu=time.process_time()-started)
        if still:
            delta=float(np.max(abs(vol-reference))/dx**2)
            r.update(status="quiet" if delta<1.e-8 and np.max(abs(U))<1.e-8 else "drifts",
                     drift_m=delta,flux_m3=U)
            return r
        df=np.array([t[0] for t in history])
        depths=np.array([t[1] for t in history])
        wetted=np.array([t[2] for t in history])
        f=df.mean(axis=0)
        out=-f[1]-f[2]
        if out<=0 or min(-f[1],-f[2])<=0 or np.any(df[:,1:3].sum(axis=1)>=0):
            if sec<dur:continue
            r.update(status="nonpositive",flux=f)
            return r
        share=-f[2]/out
        swing=float(np.ptp(df[:,2]/df[:,1:3].sum(axis=1)))
        qerr=max(abs(out/q-1),abs(f[0]/q-1))
        stable=swing<.002 and np.ptp(depths)<.0001 and qerr<.001
        if not stable and sec<dur:
            r.update(extended=dict(swing=swing,mismatch=qerr,stage_range=np.ptp(depths)))
            continue
        status="steady" if stable else "unsettled"
        if balance/max(dtot,1.e-12)>=1.e-6 or peak>=1.e-8:status="boundary_failure"
        if np.any(df[:,1:3]>0):status="reverse"
        crest_wet=np.min(wetted)>1.e-5 if name[1]=="2" else np.max(wetted)<=1.e-5
        result=OBS[name]
        lo,hi=result["closure_range"]
        r.update(status=status,mean_flux=f,share=share,alternate_share=f[5]/out,
                 swing=swing,mismatch=qerr,relative_closure=balance/dtot,
                 level_range=np.ptp(depths),wet_ridge_range=[float(min(wetted)),float(max(wetted))],
                 regime=bool(crest_wet),mean_approach=depths.mean(),
                 level_ok=bool(abs(depths.mean()/h-1)<=.05),
                 in_span=bool(lo<=share<=hi),observed=result["fraction"],
                 error_points=100*(share-result["fraction"]),wetting_transfer=f[4]/q,
                 balance_side09=(f[3]+f[4]-f[5])/q)
        return r
    raise RuntimeError("time loop did not finish")


def entry(name,tag):
    assert name in OBS and tag in OPTIONS
    file=FOLDER/(name+"-"+tag+".json")
    if file.exists():
        r=json.loads(file.read_bytes())
        assert r["source"]==sha(DATA)
        return
    r=trial(name,tag,**OPTIONS[tag])
    p=json.dumps(r,allow_nan=False,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item())
    file.write_text(p)
    print(name,tag,r["status"],r.get("share"),r.get("regime"),r.get("cpu"),r.get("failure"),flush=True)


if __name__=="__main__":
    FOLDER.mkdir(exist_ok=True,parents=True)
    for name in sys.argv[1].split(","):
        for tag in sys.argv[2:]:
            entry(name,tag)
