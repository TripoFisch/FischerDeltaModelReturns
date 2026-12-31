"""Move only past, nontidal changes between predeclared connected stations."""
from math import asin,ceil,cos,radians,sin,sqrt
import numpy as np
from memory import tidal

CLOCK=np.arange(-30*24,1)
PAIRS={"SRH":("FPT",),"SDC":("SRH","FPT"),"DLC":("SDC",),"GSS":("SDC",),
       "RVB":("SDC",),"EMM":("RVB","SDC"),"ANH":("PPT",),"OH4":("OLD",),"OBI":("OH4",)}


def lower_time(sender,target):
    a,b=map(radians,sender)
    c,d=map(radians,target)
    distance=2*6371000*asin(sqrt(sin((c-a)/2)**2+cos(a)*cos(c)*sin((d-b)/2)**2))
    return max(1,ceil(distance/7200))


def stable(hours,q):
    if len(hours) and hours[-1]>0:
        raise ValueError("Future flow")
    x=q[hours>=-6]
    return bool(len(x)>=4 and np.median(abs(x))>.1 and
                max(np.mean(x>0),np.mean(x<0))>=.8)


def cleaned(hours,values):
    if len(hours)<2 or hours[-1]>0 or np.any(np.diff(hours)<=0):
        raise ValueError("Disordered or future input")
    positions=np.searchsorted(hours,CLOCK)
    left=hours[np.maximum(positions-1,0)]
    right=hours[np.minimum(positions,len(hours)-1)]
    ok=(CLOCK>=hours[0])&(CLOCK<=hours[-1])&((right-left<=2.)|(CLOCK==right))
    regular=np.where(ok,np.interp(CLOCK,hours,values),np.nan)
    smoothed=np.full(len(CLOCK),np.nan)
    smoothed[2:]=np.median(np.lib.stride_tricks.sliding_window_view(regular,3),axis=1)
    return smoothed


def lag_fit(up,down,first):
    """Use only the historic signal. A disjoint recent interval checks persistence."""
    x=up[6:]-up[:-6]
    y=down[6:]-down[:-6]
    hours=CLOCK[6:]
    best=None
    opposing=0.
    for lag in range(first,73):
        donor=x[:-lag]
        target=y[lag:]
        t=hours[lag:]
        paired=np.isfinite(donor)&np.isfinite(target)
        training=paired&(t>=-552)&(t<-72)
        count=int(training.sum())
        if count<120:
            continue
        a,b=donor[training],target[training]
        u,v=a-a.mean(),b-b.mean()
        den=float(np.sqrt((u@u)*(v@v)))
        if den<=1.e-14:
            continue
        r=float((u@v)/den)
        opposing=max(opposing,-r)
        if r<.35 or (best and r<=best["r"]):
            continue
        gain=float(np.clip((a@b)/(a@a),0.,1.))
        recent=paired&(t>=-72)
        ok=int(recent.sum())>=24 and np.mean(abs(target[recent]-gain*donor[recent]))<np.mean(abs(target[recent]))
        best=dict(lag=lag,r=r,gain=gain,fit=count,check=int(recent.sum()),qualified=bool(ok))
    if best:
        best['opposing']=opposing
        best['veto']=opposing>=best['r']
    return best


def agreed(ensemble):
    return np.maximum(0.,np.min(ensemble,axis=0))-np.maximum(0.,-np.max(ensemble,axis=0))


def incoming(up,lag,gain,anchor,h):
    if anchor>0:
        raise ValueError("Future receiving observation")
    available=np.flatnonzero(np.isfinite(up))
    if not len(available):
        return np.zeros(len(h))
    last=CLOCK[available[-1]]
    # The series contains NaNs at unsupported hours, so interpolation may not
    # span a missing observation. Hold only beyond the final supported hour.
    times=np.minimum(last,np.r_[anchor,h]-lag)
    values=np.interp(times,CLOCK,up,left=np.nan,right=np.nan)
    delta=gain*(values[1:]-values[0])
    return np.where(np.isfinite(delta),delta,0.)


def combine(state,h,anchor,last,prior,sender=None,fit=None):
    assert anchor<=0 and np.all(h>0)
    tide=np.stack([tidal(state,h+shift)-tidal(state,[anchor+shift])[0] for shift in (-1.,0.,1.)])
    phase=last+agreed(tide)
    values=dict(anchor=np.full_like(phase,last),phaseClock=phase,travel=phase.copy(),agreement=phase.copy())
    values.update(unguarded=phase.copy(),unguardedAgreement=phase.copy())
    if sender is not None and fit and fit["qualified"]:
        pulse=np.stack([incoming(sender,scale*fit["lag"],fit["gain"],anchor,h) for scale in (.8,1.,1.25)])
        values["unguarded"]+=pulse[1]
        values["unguardedAgreement"]+=agreed(pulse)
        if not fit["veto"]:
            values["travel"]+=pulse[1]
            values["agreement"]+=agreed(pulse)
    blend=np.clip((50-h)/25.,0.,1.)
    for k,v in values.items():
        values[k]=np.maximum(0.,prior+blend*(v-prior))
        assert np.isfinite(values[k]).all()
        np.testing.assert_array_equal(values[k][h>=50],prior[h>=50])
    return values
