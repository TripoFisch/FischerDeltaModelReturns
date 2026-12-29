"""Physical tee run with Sturgeon's native depth-averaged flooded block."""
from collections import Counter, deque
import json
import sys
import time

import fdmr_py
import numpy as np

from flume_one import B, TOP, DATA, INPUTS, BLOCKS, SCENARIOS, interval
from marsh import sha, save, HERE, MC

SCHEMES=("explicit","semi-implicit")
FOLDER=MC/"tee"
NAMES=("low","med","high")


def mesh(c,n,mirror,roughness):
    dx=B/n
    side=int(round(-BLOCKS[c]["sections"][9]["coord"]*n))
    entry=int(round(INPUTS["approach_length_m"]/dx))
    nx,ny=3*n+entry,n+side
    i,j=np.meshgrid(np.arange(nx),np.arange(ny))
    if mirror:
        i=nx-1-i
    river=j>=side
    branch=(i>=2*n)&(i<3*n)
    active=river|branch
    bed=np.where(active,0.,np.nan).ravel().tolist()
    openings=[]
    for node,(mask,normal) in enumerate(((river&(i==nx-1),0 if mirror else 1),
             (river&(i==0),1 if mirror else 0),(branch&(j==0),2))):
        faces=[(int(cell),normal) for cell in np.flatnonzero(mask)]
        assert len(faces)==n
        openings.append((node,faces,[]))
    block=(nx,ny,dx,bed,[roughness]*len(bed),openings,(-1,-1),([],[],[]))
    xs=(np.arange(nx)-3*n+.5)/n
    ys=(np.arange(side)-side+.5)/n
    return block,active,xs,ys


def interpolate(c,H,xs,ys,n):
    x=np.mean(H[-n:,:],axis=0)
    y=np.mean(H[:-n,2*n:3*n],axis=1)
    assert np.isfinite(x).all() and np.isfinite(y).all()
    profiles=[np.interp(s["coord"],xs,x) if s["at"]=="x" else
              np.interp(s["coord"],ys,y) for s in BLOCKS[c]["sections"]]
    return np.array(profiles)


def score(c,r,profiles):
    model=BLOCKS[c]
    target=model["fraction"]
    cells=model["sections"]
    outer=np.array([3,9])
    if not r["still"]:
        bias=profiles[outer]-r["tail_levels_m"]
        allowance=np.array([cells[j]["span_m"]+.000405 for j in outer])
        r.update(edge_mm=bias*1000,edge_ok=bool(np.all(abs(bias)<=allowance)),
                 allowed_mm=allowance*1000)
    inside=[k for k in range(10) if k not in outer]
    e=1000*(profiles[inside]-np.array([cells[k]["mean_m"] for k in inside]))
    spread=np.array([cells[k]["span_m"]*1000+.405 for k in inside])
    low,high=interval(target)
    r.update(profiles_mm=profiles*1000,errors_mm=e,stage_mm=np.sqrt(np.mean(e**2)),
             missing_spread=int(np.sum(abs(e)>spread)),observed_fraction=target,bounds=[low,high],
             in_window=low<=r["branch"]<=high,error_points=100*(r["branch"]-target))


def simulate(c,scheme,key):
    still=key=="still"
    mirror=key=="mirror"
    case=key if key in SCENARIOS else "reference"
    scale,roughness,qscale,field=SCENARIOS[case]
    n=8*scale
    dt=.05/scale/(4 if key=="quick" else 1)
    per_second=round(1/dt)
    blocks,active,xs,ys=mesh(c,n,mirror,roughness)
    nx,ny,dx=blocks[:3]
    target=BLOCKS[c]
    levels=[target["sections"][i][field] for i in (3,9)]
    mean=np.mean(levels)
    if still:levels=[mean,mean]
    q=0 if still else target["total_m3s"]*qscale
    seconds=10 if still else 240
    ramp=np.minimum(1.,np.arange(1,per_second*seconds+1)/(10*per_second))
    stage=[(j+1,(mean+(v-mean)*ramp).tolist()) for j,v in enumerate(levels)]
    setup=([mean]*3,[],[[mean]])
    started=time.monotonic()
    sv=fdmr_py.SaintVenant(3,[],[],[],[blocks],setup,dt,len(ramp),.7,1.e-9,stage,
             [(0,(q*ramp).tolist())],[],flooded_scheme=scheme)
    cells,links,breaches=sv.block_layout(0)
    np.testing.assert_array_equal(sorted(cells),np.flatnonzero(active))
    bid=np.array([b for b,k,s in breaches])
    sign=np.array([s for b,k,s in breaches])
    assert len(bid)==3*n and len(cells)==n*(nx+len(ys))
    def snapshot():
        v,p=sv.block_water(0)
        f=np.array(p[len(links):])
        vol=np.asarray(v)
        flux=np.bincount(bid,weights=f*sign,minlength=3)
        assert np.isfinite(vol).all() and np.isfinite(flux).all()
        return vol,flux
    v,F=snapshot()
    H0=v.sum()
    np.testing.assert_allclose(v,dx*dx*mean,rtol=1.e-10)
    assert abs(F).max()==0
    count=Counter()
    low=high=mean
    peak=continuity=0.
    span=deque(maxlen=10)
    r=dict(case=c,scheme=scheme,scenario=key,n=n,dt=dt,dx=dx,still=still,mirror=mirror,
           source=sha(DATA),input_m3s=q,roughness=roughness,tail_levels_m=levels,
           inlet_m=(nx-3*n)*dx,branch_m=len(ys)*dx,active=int(active.sum()),initial=H0)
    qnorm=q if q else .001
    total_transfer=0.
    for t in range(1,seconds+1):
        for k in range(per_second):
            step=(t-1)*per_second+k
            try:
                count[sv.step([],[])]+=1
            except ValueError as error:
                r.update(failure=str(error),at=step*dt,status="failed",nsteps=dict(count))
                return r
            nodes=sv.node_levels()
            peak=max(peak,*[abs(nodes[j]-s[step]) for j,s in stage])
        v,f=snapshot()
        through=f-F
        F=f
        total_transfer+=np.sum(abs(through))
        residual=abs((v.sum()-H0)-f.sum())
        continuity=max(continuity,residual)
        H=np.full((ny,nx),np.nan)
        H.ravel()[cells]=v/(dx*dx)
        if mirror:H=H[:,::-1]
        low=min(low,np.min(v)/(dx*dx))
        high=max(high,np.max(v)/(dx*dx))
        profiles=interpolate(c,H,xs,ys,n)
        span.append((through/qnorm,profiles))
        if not (still and t==seconds or t in (120,240)):
            continue
        share=np.array([z for z,_ in span])
        fields=np.array([z for _,z in span])
        inlet,main,branch=share.mean(axis=0)
        pressure_delta=np.ptp(fields,axis=0).max()
        flow_delta=np.ptp(share[:,2])
        balance=max(abs(inlet-q/qnorm),abs(main+branch+q/qnorm))
        good=pressure_delta<1.e-5 and flow_delta<1.e-4 and balance<1.e-4
        if not good and t<seconds:
            r["extension"]=[pressure_delta,flow_delta,balance]
            continue
        worst=continuity/max(total_transfer,1.e-4)
        stable="steady" if good else "unsettled"
        if low<=0 or high>TOP:stable="outside_section"
        if (not still and worst>=1.e-6) or peak>1.e-9:stable="boundary_failure"
        r.update(status=stable,time=t,nsteps=dict(count),peak_stage_error=peak,
             total_abs_m3=total_transfer,peak_balance_m3=continuity,continuity=worst,
             min_m=low,max_m=high,tide_min_m=fields.min(),tide_max_m=fields.max(),
             stage_swing_m=pressure_delta,share_swing=flow_delta,closure=balance,
             main=-main,branch=-branch,inlet=inlet,
             reverse=bool(main>0 or branch>0),net_m3=f,final_m3=v.sum(),
             seconds=time.monotonic()-started)
        score(c,r,fields.mean(axis=0))
        return r
    raise AssertionError("terminal step absent")


def record(c,scheme,key):
    assert scheme in SCHEMES and c in NAMES and key in (*SCENARIOS,"still","mirror","quick")
    fp=FOLDER/(c+"-"+scheme+"-"+key+".json")
    if fp.exists():
        r=json.loads(fp.read_bytes())
        assert r["source"]==sha(DATA)
        return r
    if key in set(SCENARIOS)-{"reference","fine"}:
        decision=json.loads((HERE/"flume-two-nominal.json").read_bytes())
        assert decision[scheme]["sensitivity"]
    r=simulate(c,scheme,key)
    fp.write_text(json.dumps(r,allow_nan=False,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else v.item()))
    print(c,scheme,key,r["status"],r.get("branch"),r.get("stage_mm"),r.get("seconds"),
          r.get("failure",""),flush=True)
    return r


if __name__=="__main__":
    FOLDER.mkdir(exist_ok=True)
    for k in sys.argv[3:]:
        record(sys.argv[1],sys.argv[2],k)
