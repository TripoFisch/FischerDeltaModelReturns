"""Daily paired errors and junction attribution. The diagnostic never substitutes a reading."""
import sys

import numpy as np
import tp_motion_review as base
import tp_switch as ts
import tp_operator as op
from tp_response import hydraulic,water,trace
from node197_geometry import normalize
from marsh import MC,HERE,CASES,clock,save,sha


def pair(t,y,a,b):
    e,f=a-y,b-y
    delta=f*f-e*e
    i=np.argmax(abs(delta))
    def rms(z):return np.mean(z*z)**.5
    def cut(z):
        return dict(rmse=rms(z),bias=z.mean(),swing=z.std(),mae=abs(z).mean(),
                    mean_sq=z.mean()**2,centered_sq=z.var())
    total=delta.mean()
    location=f.mean()**2-e.mean()**2
    shape=f.var()-e.var()
    np.testing.assert_allclose(total,location+shape,atol=1.e-7)
    u=np.arange(len(y))!=i
    influence=dict(index=i,time=t[i],reading=y[i],left=rms(e[u]),right=rms(f[u]))
    return dict(left=cut(e),right=cut(f),n=len(y),observed=y.mean(),sd=y.std(),
          ratio=rms(f)/rms(e),delta=total,offset=location,varying=shape,
          fraction=location/total if abs(total)>1.e-8 else None,removed=influence)


def positions(t,y,zero,one):
    dx,sites=op.projections()
    weights={"junction":1.,"cell":0.,**{k:1.-2.*x/dx for k,x in sites.items()}}
    assert 0<=min(weights.values()) and max(weights.values())<=1.
    a=zero[:,1:]
    b=one[:,1:]
    summary={}
    for name,w in weights.items():
        v=np.array([w,1.-w])
        p,q=a@v,b@v
        if name=="legacy":
            np.testing.assert_allclose(p,zero[:,0],atol=1.e-9)
            np.testing.assert_allclose(q,one[:,0],atol=1.e-9)
        r=summary[name]=pair(t,y,p,q)
        parts=((b-a)*v*(p+q-2*y)[:,None]).mean(axis=0)
        np.testing.assert_allclose(parts.sum(),r["delta"],atol=1.e-7)
        r.update(node_weight=w,junction=parts[0],cell=parts[1])
        scale=[1.,*op.SCALE] if name in ("platform","legacy") else [1.]
        r["scaled"]={str(s):op.rmse(q-s*y)/op.rmse(p-s*y) for s in scale}
    return summary


def sensors(t,y,m):
    valid=m&np.isfinite(y)
    adjacent=valid[1:]&valid[:-1]
    differences=np.abs(np.diff(y)[adjacent])
    out=dict(valid=valid.sum(),lost=m.sum()-valid.sum())
    if len(differences):
        median=np.median(differences)
        out.update(repeats=int((differences==0).sum()),greatest=differences.max(),
                  median=median,above_ten_times_median=int((differences>10*median).sum()))
    return out


def history(c,a):
    z=trace(c,a)
    with ts.repeat(c,a) as f:
        t=f["times"]
        q=-f["effective"].astype(float)
        demanded=-f["applied"].astype(float)
        ec=f["ec"]
    y=hydraulic(c,a)
    np.testing.assert_array_equal(t,y[0])
    return dict(t=t,effective=q,instant=demanded,ec=ec,pins=y,receipt=sha(HERE/(c+"-"+a+"-trace.json")),
                issue_estimate=z["initial_tp"])


def level(c,v,lo,hi,raw):
    t=v["t"]
    h=(t-clock(c)[0])/3600.
    k=(h>lo)&(h<=hi)
    q=v["effective"][k].sum(axis=1)
    demand=v["instant"][k]
    result=dict(totals_m3=300*v["effective"][k].sum(axis=0),issued_m3=300*demand.sum(axis=0),
           mean=q.mean(),sd=q.std(),toggle=np.sum((demand[1:]>0)!=(demand[:-1]>0),axis=0))
    r=(t>clock(c)[0])&(t%900==0)
    np.testing.assert_array_equal(raw["t"],t[r])
    for label,site,j in (("151","TPP",1),("TPP","TPP",2),("TPI","TPI",3),("TPS","TPS",5)):
        depth=v["pins"][j]
        if depth is None:continue
        p=depth[r]
        o=raw[site]
        u=k[r]&np.isfinite(o)
        point=result[label]=dict(n=u.sum())
        if u.sum()>=24:
            point.update(observed=o[u].mean(),measured_swing=o[u].std(),
                         low_instrument=(o[u]<=2.).sum(),low_model=(p[u]<=2.).sum(),**op.error(p[u],o[u]))
    return result


def review(c,ref,arms):
    lo,end=clock(c)
    path=op.PRIOR/(c+"-observed.npz")
    with np.load(path) as f:
        j=list(f["names"]).index(ts.ci.TP)
        t=f["t"]
        y=f["actual"][:,j]
        hold=float(f["hold"][j])
    assert t[0]==lo+900 and t[-1]==end
    raw=water.obs(c)
    np.testing.assert_array_equal(t,raw["t"])
    duration=(end-lo)/3600.
    h=(t-lo)/3600.
    x={a:history(c,a) for a in [ref,*arms]}
    for a,d in x.items():
        with np.load(MC/(c+"-"+a+".npz")) as f:
            np.testing.assert_array_equal(t,f["t"])
            np.testing.assert_allclose(f["y"][:,j],d["ec"][:,0],rtol=1.e-10)
    output=dict(duration_h=duration,site=ts.ci.TP,observed=sha(path),
           traces={a:r["receipt"] for a,r in x.items()},reference=ref,
           initial={a:r["issue_estimate"] for a,r in x.items()},windows={})
    days={str(k+1):(k*24,(k+1)*24) for k in range(14)}
    blocks={"whole":(0,duration),**days,"first_half":(312,324),"second_half":(324,336)}
    for name,(a,b) in blocks.items():
        if b>duration:continue
        included=(h>a)&(h<=b)
        mask=included&np.isfinite(y)
        part=output["windows"][name]=dict(interval=[a,b],coverage=sensors(t,y,included),
            water={k:level(c,r,a,b,raw) for k,r in x.items()})
        if mask.sum()<24:continue
        if np.isfinite(hold):part["hold"]=op.error(np.full(mask.sum(),hold),y[mask])
        for k in arms:
            p,q=x[ref]["ec"],x[k]["ec"]
            row=part[k]=pair(t[mask],y[mask],p[mask,0],q[mask,0])
            if name in ("whole","14","first_half","second_half"):
                row["spatial"]=positions(t[mask],y[mask],p[mask],q[mask])
                hour=mask&(t%3600==0)
                if hour.sum()>=12:row["hourly"]=pair(t[hour],y[hour],p[hour,0],q[hour,0])
        if name=="14":print(c,name,[(k,round(part[k]["ratio"],3)) for k in arms])
    return output


def main(label,arms):
    result={}
    for c in ("aug19","sep03","oct03","nov19"):
        ref="dref" if c in ("aug19","oct03","sep03") else "intref"
        assert trace(c,ref)["forecast"]==sha(MC/(c+"-"+ref+".npz"))
        with np.load(MC/(c+"-"+ref+".npz")) as u,np.load(MC/(c+"-nbase.npz")) as v:
            np.testing.assert_array_equal(u["y"],v["y"])
        result[c]=review(c,ref,arms)
    save(label+"-tail.json",normalize(result))


if __name__=="__main__":main(sys.argv[1],sys.argv[2:])
