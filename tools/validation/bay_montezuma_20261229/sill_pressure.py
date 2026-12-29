"""Four reduced closures for a raised inlet to parallel channels in the WUR flume."""
import json
import numpy as np
from marsh import HERE,sha,save

DATA=HERE/"sill-observations.json"
FLOW={"1":(.0204,.0968),"2":(.0355,.146)}
METHODS=("conveyance","face","incoming","direction")
ALTS=dict(reference={},halves=dict(nslice=256),design=dict(design=True),flat=dict(tilt=0.),
          reflect=dict(tilt=-1.),design_reflect=dict(design=True,tilt=-1.),
          full=dict(width=1.),blocked=dict(block=True),crest92=dict(crest=.092),
          observed_low=dict(crest=.092,low_shut=True),main_small=dict(main=1.5),
          main_large=dict(main=1.7),side_small=dict(side=.6),side_large=dict(side=.8),
          smooth=dict(factor=.75),rough=dict(factor=1.25),
          shallow=dict(depth=.95),deep=dict(depth=1.05),weak=dict(current=.95),strong=dict(current=1.05))
G=9.80665
N=.0029**(1/6)/26
DESIGN={"A":.025,"B":.050,"C":.050,"D":.075}
RAMP={"A":0.,"B":.025,"C":-.025,"D":0.}
L=3.95
D=12-(4+7.95)/2


def solve(case,laser,method,main=1.6,side=.7,width=.5,crest=.1,tilt=1.,factor=1.,
          low_shut=False,block=False,current=1.,depth=1.,nslice=128,design=False):
    shape,phase=case
    q,h=FLOW[phase]
    q*=current
    h*=depth
    n=N*factor
    t=(np.arange(nslice)+.5)/nslice
    z=(DESIGN[shape] if design else .1*(1-laser))+RAMP[shape]*tilt*(2*t-1)
    y=np.maximum(h-z,0)
    normal=1/np.hypot(1,L*(1-t)/(side*width))
    open_m2=L*np.mean(y)
    tilted_m2=L*np.mean(y*normal)
    crest_m2=0. if block or (phase=="1" and low_shut) else (12-7.95)*max(h-crest,0)
    info=dict(flow=q,depth=h,roughness=n,open_m2=open_m2,crest_m2=crest_m2,tilted_m2=tilted_m2,
              upstream_ms=q/(main*h))
    if min(open_m2,tilted_m2)<=0: return dict(**info,issue="no submerged area")
    def factor_of(w):
        r=w*h/(2*h+w)
        return (n*n*D/(r**(4/3))+(0 if method=="conveyance" else .5/G))/(w*h)**2
    a=factor_of(main)
    b=factor_of(side)
    wet=(tilted_m2 if method=="direction" else open_m2)+crest_m2
    if method!="conveyance":
        b+=.5/G/(wet*wet)
    incoming=(q/(main*h))**2/(2*G)*open_m2/wet if method=="incoming" else 0.
    # a(q - qs)^2 = b qs^2 + incoming. Each side is monotone
    # on the physical interval, so no ambiguous choice of root.
    info["head_available_mm"]=1000*(a*q*q-incoming)
    if info["head_available_mm"]<=0:return dict(**info,issue="no interior root")
    lo,hi=0.,q
    for _ in range(60):
        qs=.5*(lo+hi)
        if b*qs*qs+incoming<a*(q-qs)**2:lo=qs
        else:hi=qs
    qm=q-qs
    assert abs(a*qm*qm-b*qs*qs-incoming)<1e-12
    assert min(qs,qm)>0
    return dict(**info,qm=qm,qs=qs,head_mm=1000*a*qm*qm,share=qs/q,balance=abs(qm+qs-q))


def one(scenario,method,observed):
    rows={c:solve(c,v["area_ratio"],method,**ALTS[scenario]) for c,v in observed.items()}
    for c,r in rows.items():
        if "issue" in r:continue
        o=observed[c]
        y=o["fraction"]
        a,b=o["closure_range"]
        r.update(error_points=100*(r["share"]-y),in_span=bool(a<=r["share"]<=b))
    bad=[c for c,r in rows.items() if "issue" in r]
    report=dict(cases=rows,failed=bad,support=8-len(bad))
    if bad:return report
    def group(p):
        vals=[r for c,r in rows.items() if c.endswith(p)]
        return dict(points=np.mean([abs(r["error_points"]) for r in vals]),
                    accepted=sum(r["in_span"] for r in vals),
                    range_points=100*np.ptp([r["share"] for r in vals]))
    p={c:r["share"] for c,r in rows.items()}
    contrast=(p["A1"]-p["D1"])/(observed["A1"]["fraction"]-observed["D1"]["fraction"])
    strong=all(p[k+"2"]>p[k+"1"] for k in "ABCD")
    shape=all(p["D1"]<p[k+"1"]<p["A1"] for k in "BC")
    return dict(**report,all=group(""),low=group("1"),high=group("2"),contrast=contrast,
                high_more=strong,tilted_inside=shape,worst_balance=max(r["balance"] for r in rows.values()))


def main():
    obs=json.loads(DATA.read_bytes())["cases"]
    assert list(obs)==[a+b for a in "ABCD" for b in "12"]
    results={key:{kind:one(key,kind,obs) for kind in METHODS} for key in ALTS}
    for kind in METHODS:
        r=results["reference"][kind]
        if r["failed"]:continue
        grid=results["halves"][kind]["cases"]
        e=max(100*abs(v["share"]-grid[c]["share"]) for c,v in r["cases"].items())
        r["grid_change"]=e
        a=results["design"][kind]["cases"]
        b=results["design_reflect"][kind]["cases"]
        for c,x in a.items():
            swapped={"B":"C","C":"B"}.get(c[0],c[0])+c[1]
            if "share" in x:assert abs(x["share"]-b[swapped]["share"])<1.e-10
    for key,group in results.items():
        baseline=group["conveyance"]
        for kind,r in group.items():
            if r["failed"]:
                r.update(useful=False,matched=False)
                continue
            tests=dict(closure=r["worst_balance"]<1.e-10,
                       refinement=results["reference"][kind].get("grid_change",999)<=.05,
                       lower_all=r["all"]["points"]<baseline["all"]["points"],
                       lower_low=r["low"]["points"]<baseline["low"]["points"],
                       high_accepted=r["high"]["accepted"]==4,
                       high_variation=r["high"]["range_points"]<5,
                       contrast=r["contrast"]>=.75,shape=r["tilted_inside"],more=r["high_more"])
            r.update(tests=tests,useful=all(tests.values()),
                     matched=all(tests.values()) and r["all"]["accepted"]==8)
    out=dict(source=sha(DATA),conditions=FLOW,n=N,alternatives=ALTS,records=results)
    save("sill-pressure.json",out)
    for kind in METHODS:
        row=results["reference"][kind]
        print(kind,", ".join("failure" if "issue" in d else "%.2f"%(100*d["share"])
                            for d in row["cases"].values()),row.get("all"),row["useful"])
        print("  challenge passes",[k for k,v in results.items() if v[kind]["useful"]])


if __name__=="__main__":main()
