"""Exact-knot accounting for successive translations and two confluences."""
import numpy as np
from pathlib import Path

import network as n


def one(step):
    t=step*np.arange(-320,6,dtype=float)
    lag={k:v*step for k,v in zip((n.C,n.W,n.L,n.R,n.V,n.A),(8.5,10.3,9.4,10.7,8.8,8.65))}
    ref={k:np.c_[t,np.full(len(t),80.)] for k in n.ALL+(n.C,n.W)}
    path={n.V:lag[n.V],n.A:lag[n.A],n.L:lag[n.V]+lag[n.L],n.R:lag[n.V]+lag[n.R],
          n.W:lag[n.V]+lag[n.W],n.C:lag[n.V]+lag[n.W]+lag[n.C]}
    sign={n.V:1.,n.A:-2.,n.L:3.,n.R:-1.,n.W:2.,n.C:4.}
    # Triangle spanning four steps with its peak at the midpoint.
    knots=np.unique(np.r_[0.,lag[n.V],lag[n.V]+lag[n.W],
                  *[v+step*np.arange(-7,1) for v in path.values()]])
    report={}
    for key in [*sign,"together","constant"]:
        data={k:v.copy() for k,v in ref.items()}
        expected=0.
        for s,a in sign.items():
            if key==s or key=="together":
                data[s][(t>=-6*step)&(t<=-2*step),1]+=a*np.array([0,1,2,1,0])
                expected+=a*4*step
        past,_=n.history(data,0)
        y=n.freeport(past,0,knots,lag)["combined"]
        volume=float(np.sum((y[1:]+y[:-1])*np.diff(knots)/2))
        assert np.isclose(volume,expected,atol=1e-8,rtol=1e-9)
        assert y[0]==0 and y[-1]==0
        if key in sign:
            oracle=np.interp(knots-path[key],t,data[key][:,1])-80
            np.testing.assert_allclose(y,oracle,atol=1e-9,rtol=0)
        for a in data.values():
            a[t>0,1]=1.e8
        prior,_=n.history(data,0)
        np.testing.assert_array_equal(y,n.freeport(prior,0,knots,lag)["combined"])
        report[key]=dict(expected=expected,received=volume)
    # A missing interval longer than one hour may not be bridged.
    past,_=n.history(ref,0)
    a=past[n.L]
    past[n.L]=a[(a[:,0]<-4*step-3600)|(a[:,0]>=-4*step+900)]
    check=n.freeport(past,0,np.array([path[n.L]-4*step]),lag)
    assert np.isnan(check["combined"][0]) and check["verona"][0]==0.
    return dict(step=step,volume_m3=report,missing=True,unchanged_after_issue=True)


def evaluate():
    return dict(cases=[one(x) for x in (900.,1800.)],
        inputs={p.name:n.digest(p) for p in [Path(__file__),Path(n.__file__),Path(n.incoming.__file__)]})
