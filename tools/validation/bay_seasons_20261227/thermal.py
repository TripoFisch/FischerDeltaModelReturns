"""Manufactured heat balances, sampled gradients and conditional station checks."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from fdmr_plugins.river_routing import heat
from fdmr_plugins.river_routing.model import Element, FlowField


def atmosphere(shape):
    return {key:np.full(shape, value) for key,value in [
        ("air_temperature",12.),("dew_point",10.),("wind_speed",2.),("sunlight",0.)]}


def mix(step, branches, initial=12., n=80):
    arr=np.ones((n,1))
    lateral=[(0,np.full(n,q),np.full(n,x)) for q,x in branches]
    with patch.object(heat,"net_flux",return_value=0.):
        return heat.run([1000.],arr,2*arr,100*arr,100*arr,step,np.full(n,10.),
                        np.array([initial]),atmosphere(arr.shape),lateral)[:,0]


def confluences():
    results={}
    for label,branches in [("equal",[(50.,18.)]),("unequal",[(20.,20.)]),
                           ("several",[(40.,20.),(10.,8.)]),("dominant",[(300.,18.)]),
                           ("missing",[(10.,float("nan"))])]:
        finite=[(q,x) for q,x in branches if np.isfinite(x)]
        q=sum(q for q,x in finite)
        through=max(100.,q)
        equilibrium=(max(0.,100.-q)*10+sum(v*x for v,x in finite))/through
        results[label]={}
        for step in (300,900,1800):
            sub=int(np.ceil(step*through/100000/0.9))
            expected=equilibrium+(12-equilibrium)*(1-step*through/(100000*sub))**sub
            a=mix(step,branches)
            b=mix(step,branches[::-1])
            lo,hi=min([10.,12.]+[x for _,x in finite]),max([10.,12.]+[x for _,x in finite])
            results[label][str(step)]={
                "expected":expected,"step_one":float(a[1]),"steady":equilibrium,
                "final":float(a[-1]),"min":float(a.min()),"max":float(a.max()),
                "bounded":bool((a>=lo-1e-10).all() and (a<=hi+1e-10).all()),
                "order_gap":float(abs(a-b).max())}
    return results


def position():
    t=np.arange(5)*900.
    out=[]
    for xx in ([500.,1500.,2750.,4100.],[600.]):
        x=np.array(xx)
        for slope in (-0.001,0.001):
            model=12+t[:,None]*0.0001+slope*x
            for at in (0.,500.,900.,1500.,2200.,4000.,4500.):
                for delta in (0.,1.5):
                    obs=12+t*0.0001+slope*np.clip(at,x[0],x[-1])+delta
                    corrected=heat.correct(model,x,t,[(at,obs)])
                    out.append({"n":len(x),"slope":slope,"at":at,"delta":delta,
                                "worst":float(np.abs(corrected-model-delta).max())})
    return out


def reach(series):
    steps=10
    t=np.arange(steps)*900.
    a=np.ones((steps,3))
    field=FlowField([Element(i*1000.,(i+1)*1000.) for i in range(3)],0,900,
                    a*50,a*100,a*0.5)
    shapes=[SimpleNamespace(width=lambda q:np.ones_like(q)*50) for _ in range(3)]
    return heat.reach_temperature(field,shapes,900,np.full(steps,10.),atmosphere(a.shape),
        [],[(1500.,series)] if series is not None else [],["middle"] if series is not None else [],
        t,4,with_source=True)


def exclusion():
    data=np.array([28.]+[10.]*4+[np.nan]*5)
    out,checks,raw=reach(data)
    original=data.copy()
    future=data.copy()
    future[7]=75.
    changed=reach(future)[0]
    assert np.allclose(data,original,equal_nan=True)
    d=data[:5]-reach(None)[0][:5,1]
    return {"reported":checks[0],"omitted_rms":round(float(np.mean(d*d)**0.5),2),
            "omitted_mean":round(float(d.mean()),2),
            "future_effect":float(abs(out-changed).max()),
            "truncated_output":out.tolist(),"weather_only":raw.tolist()}


def evaluate():
    return {"sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [Path(__file__),Path(heat.__file__)]},
            "mix":confluences(),"position":position(),"exclusion":exclusion()}


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
