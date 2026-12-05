"""Independent point oracle for the serialized P1+curl(psi)/H carrier.

This oracle must be checked against the actual native sampler before scores.
It is not a nodal reprojection and is not evidence of native integration alone.
"""
from __future__ import annotations
import numpy as np


class Sampler:
    def __init__(self,t,xy,tri,depth,level,u,v,psi_hi,psi_lo,bubble_hi,bubble_lo):
        self.t=np.asarray(t,float);self.xy=np.asarray(xy,float);self.tri=np.asarray(tri,int)
        self.depth=np.asarray(depth,float);self.level=np.asarray(level,float)
        self.base=np.asarray(u,float)+1j*np.asarray(v,float)
        self.psi=np.asarray(psi_hi,float)+np.asarray(psi_lo,float)
        self.bubble=np.asarray(bubble_hi,float)+np.asarray(bubble_lo,float)
        shape=(len(self.t),len(self.depth))
        if (len(self.t)<2 or not np.all(np.diff(self.t)==3600) or self.xy.shape!=(len(self.depth),2)
                or any(a.shape!=shape or not np.isfinite(a).all() for a in [self.level,self.base,self.psi,self.bubble])):
            raise ValueError('Incomplete or nonfinite frozen carrier support')
        if np.any(self.depth[None,:]+self.level<.1):raise ValueError('This declared prototype requires fully wet native-supported cells')
        points=self.xy[self.tri];self.d1=points[:,1]-points[:,0];self.d2=points[:,2]-points[:,0]
        self.det=self.d1[:,0]*self.d2[:,1]-self.d1[:,1]*self.d2[:,0]
        if np.any(abs(self.det)<=1e-12):raise ValueError('Degenerate carrier triangle')

    def interval(self,t):
        if not np.isfinite(t) or t<self.t[0] or t>self.t[-1]:raise ValueError('No endpoint hold or time extrapolation permitted')
        i=int(np.searchsorted(self.t,t,side='right')-1);i=min(i,len(self.t)-2)
        return i,float((t-self.t[i])/(self.t[i+1]-self.t[i]))

    def at(self,t,triangle,weights,view=None,corrected=True):
        ids=np.asarray(triangle,int);w=np.asarray(weights,float)
        if (ids.ndim!=1 or w.shape!=(len(ids),3) or np.any(ids<0) or np.any(ids>=len(self.tri))
                or not np.isfinite(w).all() or np.any(w < -1e-10) or not np.allclose(w.sum(axis=1),1,rtol=0,atol=1e-10)):
            raise ValueError('Explicit contained triangles and barycentric weights required')
        i,a=self.interval(t);nodes=self.tri[ids]
        base=self.base if view is None else np.asarray(view,dtype=np.complex128)
        if base.shape!=self.base.shape:raise ValueError('View must retain the exact field clock')
        vector=(1-a)*base[i]+a*base[i+1]
        h=self.depth+(1-a)*self.level[i]+a*self.level[i+1]
        point_h=np.sum(h[nodes]*w,axis=1)
        answer=np.sum(vector[nodes]*w,axis=1)
        if corrected:
            psi=(1-a)*self.psi[i]+a*self.psi[i+1]+4*a*(1-a)*self.bubble[i]
            dp1=psi[nodes[:,1]]-psi[nodes[:,0]];dp2=psi[nodes[:,2]]-psi[nodes[:,0]]
            gx=(dp1*self.d2[ids,1]-dp2*self.d1[ids,1])/self.det[ids]
            gy=(self.d1[ids,0]*dp2-self.d2[ids,0]*dp1)/self.det[ids]
            answer+=(gy-1j*gx)/point_h
        if not np.isfinite(answer).all() or np.any(point_h<.1):raise ValueError('Invalid candidate support cannot censor observations')
        return answer,point_h

    def mean(self,start,end,triangle,weights,view=None,corrected=True):
        """Fixed8-point Gauss–Legendre integral on every knot-bounded piece."""
        if not start<end:raise ValueError('Mean interval must have positive duration')
        self.interval(start);self.interval(end)
        breaks=np.r_[start,self.t[(self.t>start)&(self.t<end)],end]
        x,w=np.polynomial.legendre.leggauss(8)
        total=np.zeros(len(triangle),complex)
        for lo,hi in zip(breaks[:-1],breaks[1:],strict=True):
            for point,weight in zip((lo+hi)/2+(hi-lo)*x/2,w,strict=True):
                total+=self.at(point,triangle,weights,view,corrected)[0]*(hi-lo)*weight/2
        return total/(end-start)
