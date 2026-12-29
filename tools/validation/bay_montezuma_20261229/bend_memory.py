"""Loss proxies on intact wet pieces of the original centerline, in projected metres."""
import json
from math import exp,pi
from itertools import groupby

import numpy as np

from bend_scales import ROOT,HERE,DEM,EXTRACT,LEVELS,ORIGINS,REACHES,channels,relief,line_samples,sha,save

TOL=1.e-9
WIDTHS=(.5,1.,2.)


def wet_sections(line,start,sample,origin,level):
    # Original vertices only. The axis owns every in-segment point
    # by construction. Clip to the predeclared entrance before sampling.
    from shapely.ops import substring
    xy=np.asarray(substring(line,start,line.length).coords)
    blocks=[]
    path=[]
    at=start
    for a,b in zip(xy[:-1],xy[1:]):
        d=np.linalg.norm(b-a)
        if d<1.e-8:continue
        t=(b-a)/d
        points=line_samples(a,b,origin)
        dist=(points-a)@t
        order=np.argsort(dist)
        dist=dist[order]
        keep=np.r_[True,np.diff(dist)>1.e-8]
        dist=dist[keep]
        p=points[order][keep]
        wet=sample(p)<level
        mask=wet[:-1]&wet[1:]
        ii=0
        for good,it in groupby(mask):
            j=ii+sum(1 for _ in it)
            if not good:
                if path:blocks.append(path)
                path=[]
            else:
                path.append((at+dist[ii],at+dist[j],t.copy()))
            ii=j
        at+=d
    if path:blocks.append(path)
    assert abs(at-line.length)<1.e-5
    return blocks


def prop(block):
    starts=np.array([q[0] for q in block])
    ends=np.array([q[1] for q in block])
    directions=np.array([q[2] for q in block])
    assert len(block)>=1 and np.all(ends>starts)
    np.testing.assert_allclose(starts[1:],ends[:-1],rtol=0,atol=1.e-6)
    a,b=directions[:-1],directions[1:]
    angles=np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],np.sum(a*b,axis=1))
    return starts,ends,directions,angles


def jump_cost(jumps,at,L):
    # All pairs, in linear time. The diagonal counts once.
    z=np.zeros(jumps.shape[1])
    cost=0.
    for i,v in enumerate(jumps):
        if i:z*=exp((at[i-1]-at[i])/L)
        cost+=v@(2*z+v)
        z+=v
    return cost


def energy(ds,t,L):
    z=t[0].copy()
    k=0.
    for d,v in zip(ds,t):
        r=z-v
        f=exp(-d/L)
        k+=(r@r)*(1-f*f)
        z=v+f*r
    tail=z-t[-1]
    return k+tail@tail,tail@tail


def response(block,L):
    starts,ends,t,rot=prop(block)
    ds=ends-starts
    f,et=energy(ds,t,L)
    b,it=energy(ds[::-1],-t[::-1],L)
    A=jump_cost(np.diff(t,axis=0),starts[1:],L)
    B=jump_cost(rot[:,None],starts[1:],L)
    np.testing.assert_allclose([f,b],[A,A],atol=TOL,rtol=TOL)
    assert min(A,B)>=-TOL
    return np.array([.5*(f+b),.5*(et+it),B])


def divide(block,w,origin):
    # Insert collinear knots only. A turn cannot disappear behind a
    # two-width chord or appear where the map is straight.
    knots=np.arange(origin*w,block[-1][1]+w,w)
    chain=[]
    for a,b,v in block:
        mid=knots[(knots>a+1.e-7)&(knots<b-1.e-7)]
        cuts=[a,*mid,b]
        chain.extend((l,r,v) for l,r in zip(cuts[:-1],cuts[1:]))
    return chain


def pressure(block,width):
    starts,_,t,rot=prop(block)
    x=starts[1:]
    if not len(rot):return []
    # The pressure maximum or minimum in any interval of zero
    # curvature occurs at an endpoint or is nearer zero than both.
    def half(x,theta):
        carry=0.
        v=[]
        for i,p in enumerate(x):
            if i:carry*=exp(-abs(x[i-1]-p)*pi/width)
            v.append(carry)
            carry+=theta[i]
        return np.array(v)
    terms=(pi/2)*(rot+half(x,rot)+half(x[::-1],rot[::-1])[::-1])
    return list(zip(x,terms))


def pilot():
    def make(angles,distances,rotation=0.):
        pos=np.r_[0.,np.cumsum(distances)]
        t=np.array([[np.cos(a+rotation),np.sin(a+rotation)] for a in angles])
        return list(zip(pos,pos[1:],t))
    assert np.allclose(response(make([0.,0.],[1.,2.]),1.),0.)
    ninety=make([0.,pi/2],[2.,2.])
    np.testing.assert_allclose(response(ninety,1.)[[0,2]],[2.,pi**2/4],atol=TOL)
    s=make([0.,pi/2,0.],[2.,1.,3.])
    predicted=np.array([4.,pi**2/2])*(1-exp(-1.))
    check=response(s,1.)
    np.testing.assert_allclose(check[[0,2]],predicted,atol=TOL)
    options=[response(make([0.,sign*pi/2,0.],np.array([2.,1.,3.])*scale,1.4),scale)
             for sign in (-1.,1.) for scale in (.003,75.)]
    for v in options:np.testing.assert_allclose(v,check,rtol=TOL,atol=TOL)
    for x in WIDTHS:
        for u in ORIGINS:
            np.testing.assert_allclose(response(divide(s,x,u),1.),check,rtol=TOL,atol=TOL)
    # Uniform curvature over a radius R=3. The exact signed-angle
    # double integral has a constant first derivative in the arc.
    R=3.
    arc=R*pi
    exact=2*(arc-1+exp(-arc))/R**2
    mesh=[]
    for m in (16,64,256,1024):
        path=make(np.linspace(0.,pi,m+1),np.r_[.5,np.ones(m-1),.5]*arc/m)
        r=response(path,1.)
        mesh.append(dict(piece=m,vector=r[0],angle=r[2],angular_error=abs(r[2]-exact)))
    assert all(a["angular_error"]>b["angular_error"] for a,b in zip(mesh[:-1],mesh[1:]))
    assert mesh[-1]["angular_error"]<2.e-5
    return dict(s_bend=check.tolist(),circle=mesh,signed_arc_exact=exact)

def info(line,blocks,w,alt):
    K={}
    for f in WIDTHS:
        cost=np.zeros(3)
        for path in blocks:
            cost+=response(path,f*w)
        K[str(f)]=cost.tolist()
    tot,tail,angular=K["1.0"]
    altK=sum(response(q,alt)[0] for q in blocks) if alt else None
    alt_delta=abs(altK/tot-1.) if alt and tot else None
    pieces=[b[-1][1]-b[0][0] for b in blocks]
    mismatch=0.
    for f in WIDTHS:
        for offset in ORIGINS:
            check=np.zeros(3)
            for b in blocks:check+=response(divide(b,f*w,offset),w)
            np.testing.assert_allclose(check,K["1.0"],rtol=TOL,atol=TOL)
            mismatch=max(mismatch,max(abs(check-K["1.0"])))
    raw=[]
    points=[]
    for b in blocks:
        _,_,t,_=prop(b)
        raw.extend(np.sum(np.diff(t,axis=0)**2,axis=1))
        points.extend(pressure(b,w))
    def extremes(larger):
        if not points:return None
        s,c=sorted(points,key=lambda p:p[1],reverse=larger)[0]
        p=line.interpolate(s)
        return dict(at=s,coefficient=c,east=p.x,north=p.y)
    largest=max(raw)/sum(raw) if sum(raw)>1.e-9 else None
    val=[v[0] for v in K.values()]
    return dict(memory=K,tail=(tail/tot if tot else None),angular_ratio=angular/tot if tot else None,
        alt_width=altK,alt_fraction=alt_delta,memory_spread=np.ptp(val)/np.mean(val) if tot else None,
        length=sum(pieces),longest=max(pieces,default=0),sections=len(blocks),wet_intervals=[
        [b[0][0],b[-1][1]] for b in blocks],turns=sum(int(n>1.e-14) for n in raw),
        dominant=largest,one_turn=bool(largest and largest>.5),
        mismatch=mismatch,positive=extremes(True),negative=extremes(False))


def evaluate(code,ref,line,sample,origin):
    w=ref["width"]
    start=ref["start"]
    lc=line.length-start
    rows={}
    for level in LEVELS:
        key=str(level)
        old=ref["smoothing"]["scaled"][key]
        median=old["dem_width"]["median"]
        b=wet_sections(line,start,sample,origin,level)
        v=info(line,b,w,median)
        v.update(dem_width=median,coverage=v["length"]/lc,survey_spread=old["across"])
        assert v["coverage"]<=1+TOL
        v["usable"]=bool(v["coverage"]>=.8 and v["turns"]>=4 and w>=30 and v["tail"] is not None and
                            v["tail"]<.2 and v["alt_fraction"] is not None and v["alt_fraction"]<.25)
        rows[key]=v
    val=[r["memory"]["1.0"][0] for r in rows.values()]
    spread=np.ptp(val)/np.mean(val) if min(val)>0 else None
    ok=all(r["usable"] for r in rows.values()) and spread is not None and spread<.25
    return dict(code=code,start=start,span=lc,width=w,levels=rows,level_spread=spread,usable=bool(ok))


def main():
    controls=pilot()
    assert sha(ROOT/"extract.zip")==EXTRACT and sha(ROOT/"dem.zip")==DEM
    path=HERE/"bend-scale-summary.json"
    report=json.loads(path.read_bytes())
    assert report["dem"]==DEM and report["extract"]==EXTRACT
    rows={}
    axes=channels()
    import rasterio
    with rasterio.Env(GDAL_CACHEMAX=12000000,GDAL_NUM_THREADS="1"):
        with rasterio.open("zip://"+str(ROOT/"dem.zip")+"!dem_delta_10m_20250312.tif") as dem:
            assert dem.crs.to_epsg()==26910
            for code in REACHES:
                _,line=axes[code]
                sample,origin=relief(dem,line)
                r=evaluate(code,report["reaches"][str(code)],line,sample,origin)
                rows[str(code)]=r
                z=r["levels"]["1.0"]
                print(code,r["usable"],round(z["coverage"],3),z["turns"],
                      *[round(a,3) for a in z["memory"]["1.0"]],flush=True)
                del sample
    save("bend-memory.json",dict(dem=DEM,extract=EXTRACT,reference=sha(path),tests=controls,
          units="EPSG:26910 metres. Memory keys are response lengths in widths. Ordered values are full vector K, included tail, full signed-angle cost.",
          reaches=rows))


if __name__=="__main__":main()
