"""Carry the last observed balance across waves, with fixed physical path lengths."""
import numpy as np
from fdmr_plugins.river_routing import model
from arrival import weights
from replay import CLOCK,NOW,STEP,SPEEDS,DAY,H
from transit import resolution
from two_arms import boundary

VARIANTS=("constant","anomaly","fraction","agreement")


def local_signal(before,provider,issue):
    t,q=provider
    if not (t[0]<=issue<t[-1] and np.all(np.diff(t)==H)):
        raise ValueError("Unavailable guidance or wrong interval")
    raw=np.interp(issue+CLOCK[NOW:],t,q)
    values=before.copy()
    values[NOW:]=np.maximum(0.,before[NOW]+(raw-raw[0]))
    return values


def route(streams,delays):
    """Evaluate the sum at a gauge downstream of every contributing branch."""
    assert set(streams)==set(delays) and all(v>0 for v in delays.values())
    return np.stack([sum(np.interp(CLOCK-delays[k]*factor,CLOCK,q) for k,q in streams.items())
                     for factor in SPEEDS])


def estimates(past,ordinary,local):
    assert 0<=min(past)<=max(past)<=NOW
    anchor=max(past)
    initial=past[anchor]
    np.testing.assert_array_equal(ordinary[:,:NOW+1],local[:,:NOW+1])
    gamma,n=weights(past,local[:,:NOW+1])
    delta=local[:,NOW+1:]-local[:,anchor,None]
    a=local[:,anchor]
    fraction=np.clip(np.divide(initial,a,out=np.ones_like(a),where=a>1.e-6),0.,1.)
    limit=resolution(past,delta.shape[1])
    accepted=np.maximum(0.,np.min(delta,axis=0)-limit)-np.maximum(0.,-np.max(delta,axis=0)-limit)
    terms={"constant":gamma@(ordinary[:,NOW+1:]-ordinary[:,anchor,None]),
           "anomaly":gamma@delta,"fraction":gamma@(fraction[:,None]*delta),"agreement":accepted}
    result={k:np.maximum(0.,initial+x) for k,x in terms.items()}
    assert all(np.isfinite(x).all() for x in result.values())
    return result,n


def forecast(inputs,agency,issue,locations,shapes,main,outlet):
    assert set(locations)==set(shapes)==set(agency)
    previous,old,new,speeds={},{},{},{}
    for key in [*locations,outlet]:
        t,q=inputs[key]
        if not len(t) or t[-1]>issue or t[0]<issue-4*DAY or np.any(np.diff(t)<=0):
            raise ValueError("Invalid clock")
        if issue-t[-1]>6*H or len(set(t[t>=issue-36*H]//H))<20:
            raise ValueError("Stale history")
        if key==outlet:
            continue
        previous[key]=np.interp(issue+CLOCK,t,q)
        join,changed=boundary(previous[key],agency[key],issue)
        old[key]=changed if key==main else join
        new[key]=local_signal(previous[key],agency[key],issue)
        before=previous[key][NOW-DAY//STEP+1:NOW+1]
        v=shapes[key].velocity(max(model.MIN_WAVE_FLOW,float(np.median(before))))
        speeds[key]=model.WAVE_TO_WATER*v
    observed={int(NOW+(s-issue)//STEP):float(v) for s,v in zip(*inputs[outlet],strict=True)
              if (s-issue)%STEP==0}
    assert observed and NOW-max(observed)<=6*H//STEP
    travel={k:m/speeds[main]+a/speeds[k] for k,(m,a) in locations.items()}
    current=issue+(max(observed)-NOW)*STEP
    if any(current-max(SPEEDS)*delay<=inputs[k][0][0] for k,delay in travel.items()):
        return None,dict(excluded="early history",travel=travel)
    ordinary=route(old,travel)
    local=route(new,travel)
    result,n=estimates(observed,ordinary,local)
    return result,dict(used=n,travel=travel)
