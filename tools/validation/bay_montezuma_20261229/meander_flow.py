"""Unfitted plan and exchange reductions. All dimensions SI, slopes dimensionless."""
import csv
from functools import lru_cache
import json
from math import hypot, sin, sqrt

import numpy as np
from scipy.optimize import brentq

from marsh import HERE,save,sha

SOURCE=HERE/"meander-observations.json"
ARCHIVE=json.loads(SOURCE.read_bytes())["selection"]
SITES=("20","21","201","204","207")
METHODS=("single","straight","divided","turn","aligned","vector","both","sheet","sheet_turn")
SHAPES={code:ARCHIVE[code]["geometry"] for code in SITES}
CASES=dict(reference={},material={"n":.012},half_exchange={"exchange":.5},
   double_exchange={"exchange":2.},short={"window":.5},long={"window":2.},
   raw={"raw":True},nominal={"nominal":True},deeper={"shift":.001},shallower={"shift":-.001})
G=9.80665
ROUGH=.010288586637464764
CONTACT=.014131587447341037


@lru_cache(None)
def bends(site,window):
    geom=SHAPES[site]
    r=geom["radius"]
    angle=geom["crossover_rad"]
    arc=2*r*angle
    tangent=geom["tangent"]
    period=2*(arc+tangent)
    size=max(3,round(period/(window*geom["top"])))
    def rotation(t):
        u=t%period
        return min(arc,u)/r-min(arc,max(0.,u-arc-tangent))/r
    offsets=[]
    for start in (0.,.25,.50,.75):
        x=[rotation(period*(i+start)/size) for i in range(size)]
        dx=np.diff(x+[x[0]])
        assert abs(dx.sum())<1e-12
        K=sum(sin(a)**2 for a in dx)
        reverse=sum(sin(-a)**2 for a in reversed(dx))
        assert abs(reverse-K)<1.e-12
        offsets.append(K)
    return dict(loss=sum(offsets)/4,offsets=offsets,samples=size,arc_fraction=2*arc/period)


def two_speeds(h,m,f,a,b,c,d):
    """Equal power drop along the valley, with conservative interfacial traction.

    Dissipative coupling is proportional to the magnitude of the
    relative velocity times its projection. Solve for the ratio of
    sheet to channel velocities first. Opposed projected shear is
    retained, so the coupling can speed one of the streams.
    """
    assert min(h,m,f,a,b,c)>0 and c<=1 and d>=0
    def resist(t):
        q=d*sqrt((t-c)**2+1-c*c)
        return a+q*(1-c*t)/m,b*t*t+q*(t-c)/f
    def eq(t):
        l,r=resist(t)
        return l-r
    if d:
        t=brentq(eq,0.,max(2./c,2*sqrt(a/b)),xtol=1.e-17,rtol=2.e-15)
    else:t=sqrt(a/b)
    x,y=resist(t)
    assert min(x,y)>0
    u=sqrt(h/x)
    v=t*u
    rel=hypot(v-u*c,u*sqrt(max(0,1-c*c)))
    shear=d*rel
    head1=a*u*u+shear*(u-c*v)/m
    head2=b*v*v+shear*(v-c*u)/f
    power=h*(m*u+f*v)
    lost=m*a*u**3+f*b*v**3+shear*rel**2
    norm=max(abs(head1-h)/h,abs(head2-h)/h,abs(power-lost)/power)
    return u,v,norm,shear*rel*rel/power


def calc(site,method,h,S,n=ROUGH,exchange=1.,window=1.,**_):
    q=SHAPES[site]
    W=q["wavelength"]
    L=W*(q["sinuosity"] if method!="straight" else 1.)
    b,w,Z,H,F=(q[k] for k in ("bottom","top","side","bank_depth","valley"))
    # The wetted perimeter excludes artificial subdivisions.
    wet=min(h,H)
    d=max(h-H,0.)
    A=wet*(b+Z*wet)
    P=b+2*wet*hypot(1,Z)
    extra=0.
    if method in ("turn","aligned","both","sheet_turn"):
        extra=bends(site,window)["loss"]/(2*G)
    def friction(m,p,l):
        return n*n*l*(p/m)**(4/3)
    if d==0 or method in ("single","straight"):
        m=A+F*d
        p=P+(F-w+2*d if d>0 else 0.)
        v=sqrt(S*W/(friction(m,p,L)+extra))
        return dict(q=m*v,main=v,sheet=0.,residual=0.,power_share=0.)
    cp=1./q["sinuosity"] if method!="aligned" else 1.
    sheet=method.startswith("sheet")
    k=CONTACT*exchange if method in ("aligned","both","vector") or sheet else 0.
    if sheet:
        m,f=A,F*d
        contact=w*L*min(1.,d/H)
    else:
        m,f=A+w*d,(F-w)*d
        contact=2*d*L
    a=friction(m,P,L)+extra
    b=friction(f,F-w+2*d,W)
    # Divide the actual exchange force per density by g since the
    # resistance law and the imposed difference are head units.
    u,v,rel,part=two_speeds(S*W,m,f,a,b,cp,k*contact/G)
    return dict(q=m*u+f*v,main=u,sheet=v,residual=rel,power_share=part)


def audit(s,method,options):
    q=SHAPES[s]
    b=q["bank_depth"]
    slope=q["valley_slope"]
    def y(h):return calc(s,method,h,slope,**options)
    center=y(b)["q"]
    jump=max(abs(y(h)["q"]/center-1) for h in (b-1.e-7,b+1.e-7))
    depths=np.unique(np.r_[np.linspace(.3*b,2*b,140),b-1.e-7,b,b+1.e-7])
    stream=[y(h) for h in depths]
    paired=s
    if s in ("20","21"):
        paired="21" if s=="20" else "20"
        assert SHAPES[s]==SHAPES[paired]
        for h in (.75*b,1.55*b):
            assert y(h)==calc(paired,method,h,slope,**options)
    change=float(np.min(np.diff([r["q"] for r in stream])))
    actual=max(r["residual"] for r in stream)
    return dict(jump=jump,change=change,max_residual=actual,
                passed=bool(jump<.001 and change>=0 and actual<1.e-8))


def series(o,s,method,meta):
    geom=SHAPES[s]
    stats=audit(s,method,o)
    errors=[]
    pct=[]
    for j,r in enumerate(ARCHIVE[s]["runs"]):
        depth=r["recorded_depth_m" if o.get("raw") else "corrected_depth_m"]+o.get("shift",0)
        slope=geom["valley_slope"] if o.get("nominal") else r["slope"]
        z=calc(s,method,depth,slope,**o)
        assert z["q"]>0 and z["residual"]<1.e-8
        actual=r["q_m3_s"]
        err=z["q"]-actual
        errors.append(err)
        pct.append(100*abs(err)/actual)
        meta.append(dict(site=s,method=method,index=j,depth_m=depth,slope=slope,
                     observed=actual,signed_error=err,abs_percent=pct[-1],**z))
    return dict(count=len(errors),mae_m3s=np.mean(np.abs(errors)),bias_m3s=np.mean(errors),
                rmse_m3s=np.mean(np.asarray(errors)**2)**.5,
                mean_percent=np.mean(pct),median_percent=np.median(pct),
                within5=sum(v<=5 for v in pct),within10=sum(v<=10 for v in pct),audit=stats)


def stats(method,o,output):
    local=[]
    groups={s:series(o,s,method,local) for s in SITES}
    losses=[]
    for j in range(3):
        def seq(field):
            return [next(r[field] for r in local if r["site"]==s and r["index"]==j)
                    for s in ("207","204","201")]
        target=seq("observed")
        predicted=seq("q")
        fraction=(predicted[0]-predicted[2])/(target[0]-target[2])
        losses.append(dict(predicted=predicted,observed=target,fraction=fraction,
             passed=bool(.5<=fraction<=1.5 and predicted[0]>predicted[1]>predicted[2])))
    def score(keys):return np.mean([groups[t]["mean_percent"] for t in keys])
    output.extend(local)
    return dict(series=groups,matched=losses,UK=score(SITES[:2]),US=score(SITES[2:]),
            mean=score(SITES),physical=all(t["audit"]["passed"] for t in groups.values()),
            contrast=all(r["passed"] for r in losses))


def main():
    out={}
    with (HERE/"meander-scores.csv").open("w",newline="") as f:
        for name,options in CASES.items():
            rows=[]
            group=out[name]={m:stats(m,options,rows) for m in METHODS}
            if name=="reference":
                writer=csv.DictWriter(f,lineterminator="\n",fieldnames=["trial",*rows[0]])
                writer.writeheader()
            for r in rows:writer.writerow(dict(trial=name,**r))
            for method,item in group.items():
                better=all(item[k]<min(group["single"][k],group["divided"][k]) for k in ("UK","US"))
                loss=max(item["series"][s]["mean_percent"]-group["divided"]["series"][s]["mean_percent"]
                         for s in SITES)
                item.update(improves=bool(better),worst_regression=loss)
    for method,r in out["reference"].items():
        r["stable"]=all(result[method]["improves"] for result in out.values())
        r["passes"]=bool(r["stable"] and r["physical"] and r["contrast"] and r["worst_regression"]<=2.)
        print(method,"UK %.2f US %.2f mean %.2f"%(r["UK"],r["US"],r["mean"]),
              "valid",r["physical"],"matched",r["contrast"],"stable",r["stable"],"passes",r["passes"])
    turns={s:{w:bends(s,w) for w in (.5,1.,2.)} for s in SITES}
    save("meander-flow.json",dict(source=sha(SOURCE),rough=ROUGH,contact=CONTACT,
          options=CASES,turns=turns,scores=out))


if __name__=="__main__":main()
