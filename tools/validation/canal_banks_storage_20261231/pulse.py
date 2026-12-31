"""Finite-volume transport of an arbitrary inlet history in measured initial water."""
import numpy as np


def transfer(volume,entry,other,incoming,initial,stages):
    """Flow is known. Transfer EC as a passive linear indicator of dissolved material."""
    v,q,b,x=[np.asarray(a,float) for a in (volume,entry,other,incoming)]
    if (v.ndim!=1 or len(v)<2 or q.shape!=v[1:].shape or b.shape!=q.shape or x.shape!=q.shape
            or np.any(v<=0.) or np.any(q<0.) or np.any(b<0.) or stages not in (1,2)
            or not all(np.isfinite(r).all() for r in (v,q,b)) or not np.isfinite(initial)):
        raise ValueError("invalid water history")
    unsupported=(q>0.)&~np.isfinite(x)
    stop=int(np.flatnonzero(unsupported)[0]) if unsupported.any() else len(q)
    if stop==0:
        return np.r_[initial,np.full(len(q),np.nan)],dict(steps=0,expected=len(q))
    y=np.full((len(v),stages),np.nan)
    y[0]=0.
    dv=np.diff(v)
    anomaly=np.where(q>0.,x-initial,0.)
    supplied=q*anomaly
    out=np.maximum(0.,q+b-dv)
    extra=np.maximum(0.,dv-q-b)
    reverse=0.
    for j in range(stop):
        a,z=v[j]/stages,v[j+1]/stages
        if stages==1:
            y[j+1,0]=(a*y[j,0]+supplied[j])/(z+out[j])
        else:
            f=q[j]-(z-a)
            if f>=0.:
                y[j+1,0]=(a*y[j,0]+supplied[j])/(z+f)
                y[j+1,1]=(a*y[j,1]+f*y[j+1,0])/(z+out[j])
            else:
                reverse-=f
                y[j+1,1]=a*y[j,1]/(z+out[j]-f)
                y[j+1,0]=(a*y[j,0]+supplied[j]-f*y[j+1,1])/z
    y+=initial
    load=supplied+(q+b+extra)*initial
    error=np.diff(y.mean(axis=1)*v)-load+out*y[1:,-1]
    relative=float(abs(error[:stop]).sum()/max(1.,abs(initial)*v[0],abs(load[:stop]).sum()))
    z=y[:stop+1]
    boundary=np.r_[initial,anomaly[:stop]+initial]
    if (not np.isfinite(z).all() or relative>1.e-9 or np.min(z)<np.min(boundary)-1.e-8 or
            np.max(z)>np.max(boundary)+1.e-8):
        raise ValueError("nonconservative solution or overshoot")
    return y[:,-1],dict(steps=stop,expected=len(q),relative=relative,reverse_m3=float(reverse),
                  extra_m3=float(extra[:stop].sum()),entry_m3=float(q[:stop].sum()))


def periodic(values,elapsed_hours):
    """Cyclic interpolation of the preceding complete 25-hour measurement window."""
    valid=np.flatnonzero(np.isfinite(values))
    if len(values)!=25 or len(valid)<18 or np.max(np.diff(np.r_[valid,valid[0]+25]))>2:
        raise ValueError("unsupported inlet cycle")
    return np.interp(elapsed_hours,valid,values[valid],period=25.)


def historical(clock,measured,targets):
    """Linear interpolation only across short gaps. Preserve all exact observations."""
    valid=np.isfinite(measured)
    t,x=clock[valid],measured[valid]
    if len(t)<2:
        return np.full(len(targets),np.nan)
    ix=np.clip(np.searchsorted(t,targets),1,len(t)-1)
    answer=np.interp(targets,t,x,left=np.nan,right=np.nan)
    answer[(t[ix]-t[ix-1]>7200)&~np.isin(targets,t)]=np.nan
    return answer
