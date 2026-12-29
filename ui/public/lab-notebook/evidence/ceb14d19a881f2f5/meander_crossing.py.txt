"""Energy exchange in newly inundated meanders. Uses earlier observations unchanged."""
import csv
from functools import lru_cache
import json
from math import cos,hypot,sin,sqrt

import numpy as np
from scipy.integrate import quad

import meander_flow as earlier
from meander_flow import ARCHIVE,CASES,CONTACT,G,HERE,ROUGH,SHAPES,SITES,SOURCE
from marsh import save,sha

TRIALS=("area","thrust","tilt","tilt_smooth","velocity",
        "tilt_exchange","thrust_exchange","tilt_impact","thrust_impact")
CONTROL=HERE/"meander-flow.json"


@lru_cache(None)
def crossing(site):
    """Length weighted by the transverse velocity cubed, two curved and two straight reaches."""
    q=SHAPES[site]
    a=q["crossover_rad"]
    r=q["radius"]
    t=q["tangent"]
    def project(theta):
        return abs(sin(theta))**3
    measured=2*(r*quad(project,-a,a)[0]+t*project(a))
    formula=4*r*(2/3-cos(a)+cos(a)**3/3)+2*t*abs(sin(a))**3
    assert abs(measured-formula)<1.e-9 and project(-a)==project(a)
    return formula


def route(site,method,h,S,n=ROUGH,exchange=1.,window=1.,**_):
    q=SHAPES[site]
    W=q["wavelength"]
    L=W*q["sinuosity"]
    b,w,Z,H,F=(q[k] for k in ("bottom","top","side","bank_depth","valley"))
    d=max(0.,h-H)
    if not d:
        return dict(**earlier.calc(site,"divided",h,S,n,exchange,window),
                    exposure=0.,turn=0.,impact=0.,tilt=0.)
    A=H*(b+Z*H)
    P=b+2*H*hypot(1,Z)
    J=.5*b*H**2+Z*H**3/3
    def friction(m,p,l):
        return n*n*l*(p/m)**(4/3)
    probe=(S*W)/friction(A+w*d,P,L)
    tilt=probe*w/(G*q["radius"])
    weight=dict(area=F*d/(A+F*d),thrust=F*d**2/(F*d**2+2*A*d+2*J),
                tilt=min(1.,d/tilt),velocity=d/(d+probe/(2*G)))
    weight["tilt_smooth"]=d/(d+tilt)
    sheet=method.endswith(("_exchange","_impact"))
    scale=weight[method.split("_",1)[0] if sheet else method]
    assert 0<=scale<=1
    if sheet:
        loss=0.
        m,f=A,F*d
        contact=w*L*scale
        impact=crossing(site)/(2*G*F) if method.endswith("_impact") else 0.
    else:
        loss=earlier.bends(site,window)["loss"]*scale/(2*G)
        m,f=A+w*d,(F-w)*d
        contact=2*d*L
        impact=0.
    a=friction(m,P,L)+loss
    c=friction(f,F-w+2*d,W)+impact
    u,v,residual,power=earlier.two_speeds(S*W,m,f,a,c,1/q["sinuosity"],CONTACT*exchange*contact/G)
    return dict(q=m*u+f*v,main=u,sheet=v,residual=residual,power_share=power,
                exposure=scale,turn=loss,impact=impact,tilt=tilt)


def continuity(site,method,options):
    q=SHAPES[site]
    h=q["bank_depth"]
    S=q["valley_slope"]
    def f(x):return route(site,method,x,S,**options)
    level=f(h)["q"]
    jump=max(abs(f(x)["q"]/level-1) for x in (h-1.e-7,h+1.e-7))
    y=np.unique(np.r_[np.linspace(.3*h,2*h,140),np.linspace(h,h*1.08,161),h-1.e-7,h+1.e-7])
    estimates=[f(x) for x in y]
    flow=np.array([z["q"] for z in estimates])
    high=np.maximum.accumulate(flow)
    loss=(1-flow/high)*100
    worst=np.argmax(loss)
    change=np.diff(flow).min()
    if site in ("20","21"):
        other="20" if site=="21" else "21"
        for x in (.91*h,1.02*h,1.45*h):
            assert f(x)==route(other,method,x,S,**options)
    residual=max(z["residual"] for z in estimates)
    return dict(jump=jump,minimum_change=change,largest_decrease_percent=loss[worst],
                at_relative_depth=y[worst]/h,maximum_residual=residual,
                passed=bool(jump<.001 and change>=0 and residual<1.e-8))


def score(method,case,options,old,writer):
    series={}
    grid={}
    for site in SITES:
        rows=[]
        for i,m in enumerate(ARCHIVE[site]["runs"]):
            h=m["recorded_depth_m" if options.get("raw") else "corrected_depth_m"]+options.get("shift",0.)
            S=SHAPES[site]["valley_slope"] if options.get("nominal") else m["slope"]
            z=route(site,method,h,S,**options)
            assert z["q"]>0 and z["residual"]<1.e-8
            obs=m["q_m3_s"]
            err=z["q"]-obs
            rows.append(dict(trial=case,site=site,method=method,index=i,depth_m=h,slope=S,observed=obs,
                             signed_error=err,abs_percent=100*abs(err)/obs,**z))
            writer.writerow(rows[-1])
        grid[site]=rows
        p=[z["abs_percent"] for z in rows]
        series[site]=dict(audit=continuity(site,method,options),count=len(p),mean_percent=np.mean(p),
                            within5=sum(v<=5 for v in p),within10=sum(v<=10 for v in p))
    def avg(sites):return np.mean([series[s]["mean_percent"] for s in sites])
    uk,us=avg(SITES[:2]),avg(SITES[2:])
    rivals=[old[k] for k in ("single","divided")]
    delta=max(series[s]["mean_percent"]-old["divided"]["series"][s]["mean_percent"] for s in SITES)
    pair=[]
    for j in range(3):
        def seq(k):return [grid[s][j][k] for s in ("207","204","201")]
        a=seq("q")
        b=seq("observed")
        ratio=(a[0]-a[2])/(b[0]-b[2])
        pair.append(dict(prediction=a,actual=b,ratio=ratio,ordered=a[0]>a[1]>a[2],
                         passes=bool(a[0]>a[1]>a[2] and .5<=ratio<=1.5)))
    return dict(series=series,UK=uk,US=us,mean=avg(SITES),matched=pair,
            improves=all(uk<z["UK"] and us<z["US"] for z in rivals),worst_regression=delta,
            physical=all(z["audit"]["passed"] for z in series.values()),
            contrast=all(z["passes"] for z in pair))


def main():
    original=json.loads(CONTROL.read_bytes())
    assert original["source"]==sha(SOURCE)
    assert original["rough"]==ROUGH and original["contact"]==CONTACT
    assert CASES==original["options"]
    results={}
    columns="trial site method index depth_m slope observed signed_error abs_percent q main sheet residual power_share exposure turn impact tilt"
    with (HERE/"meander-crossing.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,lineterminator="\n",fieldnames=columns.split())
        w.writeheader()
        for case,o in CASES.items():
            old=original["scores"][case]
            for m in ("single","divided","turn","both","sheet"):
                prior=earlier.stats(m,o,[])
                assert all(abs(prior[t]-old[m][t])<1.e-10 for t in ("UK","US","mean"))
            results[case]={s:score(s,case,o,old,w) for s in TRIALS}
    for m,r in results["reference"].items():
        stable=all(row[m]["improves"] for row in results.values())
        eligible=stable and r["physical"] and r["contrast"] and r["worst_regression"]<=2.
        r.update(stable=stable,passes=bool(eligible))
        print(m,round(r["UK"],3),round(r["US"],3),round(r["worst_regression"],3),
             "smooth",r["physical"],"contrast",r["contrast"],"stable",stable,"pass",eligible)
    save("meander-crossing.json",dict(source=sha(SOURCE),control=sha(CONTROL),
        projected_length={s:crossing(s) for s in SITES},scores=results))


if __name__=="__main__":main()
