"""Explicit geographic interpolation and vector metrics on supplied masks."""
from __future__ import annotations
import numpy as np


def containing_weights(x,y,tri,px,py):
    """P1 weights in actual supplied triangles; no nearest-water extrapolation."""
    xy=np.c_[x,y]; triangles=np.asarray(tri,int); p=xy[triangles]
    lo,hi=p.min(axis=1),p.max(axis=1)
    found=np.full(len(px),-1,int); weights=np.full((len(px),3),np.nan)
    for i,point in enumerate(np.c_[px,py]):
        can=np.flatnonzero(((point>=lo-1e-7)&(point<=hi+1e-7)).all(axis=1))
        for j in can:
            a,b,c=p[j]
            matrix=np.stack([b-a,c-a],axis=1)
            if abs(np.linalg.det(matrix))<=1e-12:
                raise ValueError('Degenerate triangle')
            uv=np.linalg.solve(matrix,point-a)
            w=np.array([1-uv.sum(),*uv])
            if (w>=-1e-10).all():
                found[i],weights[i]=j,w
                break
    return found,weights


def sample(values,triangles,weights):
    a=np.asarray(values)
    return np.sum(a[...,triangles]*weights,axis=-1)


def vector_scores(o,m):
    o,m=np.asarray(o,complex),np.asarray(m,complex)
    if o.shape!=m.shape or not np.isfinite(o).all() or not np.isfinite(m).all():
        raise ValueError('Explicit common finite mask required')
    if not o.size:
        return {'pairs':0}
    error=m-o
    a,b=o-o.mean(),m-m.mean()
    scale=np.sqrt(np.mean(abs(a)**2)*np.mean(abs(b)**2))
    rho=np.mean(np.conj(a)*b)/scale if scale>0 else complex(np.nan,np.nan)
    direction=(abs(o)>=.1)&(abs(m)>0)
    return {'pairs':int(o.size),'vector_rmse_mps':float(np.sqrt(np.mean(abs(error)**2))),
            'east_bias_mps':float(error.real.mean()),'north_bias_mps':float(error.imag.mean()),
            'speed_bias_mps':float((abs(m)-abs(o)).mean()),'speed_mae_mps':float(abs(abs(m)-abs(o)).mean()),
            'demeaned_complex_correlation_magnitude':float(abs(rho)) if np.isfinite(rho) else None,
            'demeaned_complex_correlation_angle_degrees':float(np.degrees(np.angle(rho))) if np.isfinite(rho) else None,
            'direction_pairs':int(direction.sum()),'direction_mae_degrees':float(abs(np.degrees(np.angle(m[direction]/o[direction]))).mean()) if direction.any() else None}


def interpolate_previous(times,observations,offset=86400):
    """Exact prior timestamp only; no gap fill or nearest-hour reuse."""
    t=np.asarray(times,int); o=np.asarray(observations)
    result=np.full(o.shape,np.nan,dtype=o.dtype)
    lookup={int(v):i for i,v in enumerate(t)}
    for i,v in enumerate(t):
        if int(v-offset) in lookup:
            result[i]=o[lookup[int(v-offset)]]
    return result
