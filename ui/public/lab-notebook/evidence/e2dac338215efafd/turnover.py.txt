"""Transport a unit inlet anomaly with conservative volume changes at both ends."""
import numpy as np


def response(volume, entry, other, stages):
    """Passive inlet tracer with backward upwind transfers.

    The inlet supplies unit tracer. Other inferred inflow carries zero. The
    downstream loss closes the prescribed storage and removes local tracer.
    The net through-flow to stage 2 is set by the storage change of stage 1.
    """
    if stages not in (1,2):
        raise ValueError("expected one or two well-mixed stages")
    v,q,b=(np.asarray(x,float) for x in (volume,entry,other))
    if (v.ndim!=1 or len(v)<2 or q.shape!=v[1:].shape or b.shape!=q.shape or
            np.any(v<=0.) or np.any(q<0.) or np.any(b<0.) or
            not all(np.isfinite(x).all() for x in (v,q,b))):
        raise ValueError("invalid water")
    dv=np.diff(v)
    added=np.maximum(0.,dv-q-b)
    withdrawal=np.maximum(0.,q+b-dv)
    reverse=0.
    y=np.zeros((len(v),stages))
    for j in range(1,len(v)):
        a=v[j-1]/stages
        z=v[j]/stages
        incoming=q[j-1]
        out=withdrawal[j-1]
        if stages==1:
            y[j,0]=(a*y[j-1,0]+incoming)/(z+out)
        else:
            # Other incoming water joins the final stage.
            f=incoming-(z-a)
            if f>=0.:
                y[j,0]=(a*y[j-1,0]+incoming)/(z+f)
                y[j,1]=(a*y[j-1,1]+f*y[j,0])/(z+out)
            else:
                reverse-=f
                y[j,1]=a*y[j-1,1]/(z+out-f)
                y[j,0]=(a*y[j-1,0]+incoming-f*y[j,1])/z
    residual=np.diff(v*y.mean(axis=1))-q+withdrawal*y[1:,-1]
    relative=np.sum(abs(residual))/max(1.,v[0],q.sum())
    if (not np.isfinite(y).all() or relative>1.e-9 or np.min(y)<-1.e-12 or np.max(y)>1.+1.e-12):
        raise ValueError("invalid tracer budget or range")
    evidence=dict(relative=float(relative),maximum=float(y.max()),reverse_m3=float(reverse),
                  gate_m3=float(q.sum()),other_m3=float(b.sum()),extra_m3=float(added.sum()),
                  withdrawal_m3=float(withdrawal.sum()),retained_m3=float(v[-1]*y[-1].mean()))
    return y[:,-1],evidence


def offsets(values,control,weight):
    """A full tidal cycle in whole hours. Only observations strictly before issue."""
    accepted=np.isfinite(values)&np.isfinite(control)
    err=values-control
    used=accepted&(weight>0.)
    fraction=weight[used].sum()/weight.sum() if weight.sum()>0. else 0.
    supported=accepted.sum()>=18
    return dict(valid=int(accepted.sum()),wet=int(used.sum()),volume_fraction=float(fraction),
                time=float(err[accepted].mean()) if supported else None,
                volume=(float(np.average(err[used],weights=weight[used])) if
                        supported and used.sum()>=6 and fraction>=.8 else None))
