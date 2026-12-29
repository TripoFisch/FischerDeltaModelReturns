"""Exact feasibility test for every positive static partition of endpoint head loss."""
import math
import numpy as np
from inlet_inputs import CASES, MODELS, BANDS, SITES, read, save
from inlet_pressure import curves

TOL = 1.e-12  # Squared feet. Numerical equality is neither a gain nor a loss.


def roots(coefficients):
    a,b,c=coefficients
    if abs(c)<1.e-14:
        return [] if abs(b)<1.e-14 else [-a/b]
    det=b*b-4.*a*c
    if det<0.:return []
    # Avoid cancellation when the smaller root approaches the origin.
    q=-.5*(b+math.copysign(math.sqrt(det),b))
    return [q/c,a/q] if q!=0. else [0.]


def solve(table,arm,same,fraction):
    poly=[]
    dates=[]
    winners={}
    for site in SITES:
        for cadence in ("all","hourly"):
            for band in BANDS:
                for c in CASES:
                    model=table[c,site,band,cadence,arm]
                    ref=table[c,site,band,cadence,"base"]
                    if not same:
                        ref=np.array([ref@np.array([1.,fraction,fraction*fraction]),0.,0.])
                    if band=="whole":
                        winners.setdefault(site+"/"+cadence,[]).append(model-ref)
                        if site=="DBI" and cadence=="all":
                            # Is improvement even possible on that date?
                            delta=model-ref
                            points=[0.,1.]
                            if delta[2]>0.:
                                vertex=-delta[1]/(2.*delta[2])
                                if 0.<vertex<1.:points.append(vertex)
                            gap=min(delta@np.array([1.,x,x*x]) for x in points)
                            dates.append([c,gap,gap> TOL])
                    poly.append(model-1.05**2*ref)
    # Find every change in truth value including the comparison tolerances.
    planes=list(np.array(poly)-np.array([TOL,0.,0.]))
    for group in winners.values():
        planes.extend(np.array(group)+np.array([TOL,0.,0.]))
    endpoints=sorted({0.,1.,*(z for p in planes for z in roots(p) if 0.<z<1.)})
    veto=np.array(poly)
    gain=np.array(list(winners.values()))
    def passes(x):
        q=np.array([1.,x,x*x])
        return bool((veto@q<=TOL).all() and ((gain@q< -TOL).sum(axis=1)>=4).all())
    open_tests=[passes(.5*(l+r)) for l,r in zip(endpoints,endpoints[1:])]
    boundary=[passes(x) for x in endpoints]
    length=sum((r-l) for l,r,good in zip(endpoints,endpoints[1:],open_tests) if good)
    exact=np.asarray(endpoints)
    for x in np.linspace(0.,1.,1001):
        j=np.searchsorted(exact,x)
        expected=boundary[j] if endpoints[j]==x else open_tests[j-1]
        assert passes(x)==expected
    return dict(root_checks=len(endpoints),any_feasible=any(boundary) or any(open_tests),
                feasible_measure=length,independent_misses=sum(v[2] for v in dates),
                date_differences_ft2=dates)


def main():
    table,gap=curves()
    w=read("discovery-complete-gauges")["method"]["profile"]
    result={}
    for arm in MODELS[1:]:
        for comparison in ("same","fixed"):
            x=solve(table,arm,comparison=="same",w)
            result[arm+"/"+comparison]=x
            print(arm,comparison,x["any_feasible"],x["feasible_measure"],x["independent_misses"])
    save("support-bounds",dict(previous=w,interpolation_gap_ft=gap,
        dates_note="Columns are start, smallest possible excess squared error and unreachable flag.",
        results=result))


if __name__=="__main__":
    main()
