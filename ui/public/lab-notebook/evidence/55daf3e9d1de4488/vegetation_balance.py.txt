"""Steady submerged-stem momentum. Positive velocity runs downstream."""
from math import log,sqrt

import numpy as np
from scipy.linalg import solve_banded

G=9.80665
VISC=1.e-6
VON=.4
BED=.0023
PROFILES=("free","gap","drag","harmonic")
ROUGH=(.012,.035,.050,.0675)


def layers(h,slope,width,m,diam,k,cd=1.,ks=BED,**_):
    """Analytical velocity laws for h, k and W in metres, and counts per m²."""
    assert min(h,width,m,diam,k,cd,ks)>0
    i=abs(slope)
    gap=1./sqrt(m)-diam
    assert gap>0
    R=h*width/(width+2*h)
    a=cd*m*diam
    f=(ks/h)**(1/3)/64
    stem=min(h,k)
    single=sqrt(G*h*i/(f+.5*a*stem))
    fast=sqrt(G*h*i)*log(h/stem)/VON
    extra=h-stem
    ratio=stem/h
    out=dict(single=single,log=single+fast,weighted=single+(1-ratio)*fast)
    if extra>0:
        u0=sqrt(G*stem*i/(f+.5*a*stem))
        hs=u0*(extra/gap)**((2/3)*(1-ratio**5))
        out["huthoff"]=ratio*single+(1-ratio)*hs
    else:out["huthoff"]=single
    for section,x in (("depth",h),("radius",R)):
        for n in ROUGH:
            out[section+str(n)]=x**(2/3)*sqrt(i)/n
    return {k:(-v if slope<0 else v) for k,v in out.items()}


def mesh(h,k,n):
    """Keep dz positive and put the sharp force jump on one face."""
    if k<h:
        j=max(1,round(n*k/h))
        z=np.r_[np.linspace(0,k,j+1),np.linspace(k,h,max(1,n-j)+1)[1:]]
    else:z=np.linspace(0,h,n+1)
    return .5*(z[:-1]+z[1:]),np.diff(z),z[1:-1]


def mixing(style,bound,h,k,gap,drag):
    base=VON*np.minimum(bound,k)
    if style=="harmonic":cap=base*gap/(base+gap)
    elif style=="free":cap=base
    else:cap=np.minimum(base,{"gap":gap,"drag":drag}[style])
    return (cap+VON*np.maximum(0,bound-k))*np.sqrt(1-bound/h)


def balance(v,dz,forcing,cd,l,dzface,wall):
    """Face stress positive in a rising velocity profile."""
    grad=np.diff(v)/dzface
    eddy=l*l*np.abs(grad)
    stress=(VISC+eddy)*grad
    bed=wall*v[0]*abs(v[0])
    local=cd*v*abs(v)
    residual=(local-forcing)*dz
    residual[0]+=bed
    residual[1:]+=stress
    residual[:-1]-=stress
    lower=-(VISC+2*eddy)/dzface
    return residual,bed,local,lower


def profile(style,h,slope,width,m,diam,k,n=64,cd=1.,ks=BED,walls=False,**_):
    assert min(h,width,m,diam,k,cd,ks)>0
    z,dz,bound=mesh(h,k,n)
    n=len(z)
    gap=1./sqrt(m)-diam
    a=cd*m*diam
    assert gap>0 and n>=8 and np.min(dz)>0
    ell=mixing(style,bound,h,k,gap,1/a)
    f=(ks/h)**(1/3)/64
    retarding=(.5*a)*(z<k)+((2*f/width) if walls else 0.)
    wall=(VON/log(1+z[0]*30/ks))**2
    dx=np.diff(z)
    driving=G*abs(slope)
    speed=layers(h,abs(slope),width,m,diam,k,cd,ks)["single"]
    u=np.full(n,speed,dtype=float)
    for step in range(90):
        r,bed,loss,c=balance(u,dz,driving,retarding,ell,dx,wall)
        residual=np.linalg.norm(r,1)/max(h*driving,1.e-30)
        if residual<1.e-10:break
        # Newton derivative is symmetric positive definite. Each
        # dissipative stress contributes to two adjacent equations.
        ab=np.zeros((3,n))
        ab[0,1:]=ab[2,:-1]=c
        ab[1,:]=2*retarding*abs(u)*dz
        ab[1,0]+=2*wall*abs(u[0])
        ab[1,1:]-=c
        ab[1,:-1]-=c
        shift=solve_banded((1,1),ab,-r)
        norm=r@r
        for power in range(42):
            alt=u+shift*.5**power
            if alt.min()<0:continue
            t=balance(alt,dz,driving,retarding,ell,dx,wall)[0]
            if t@t<norm:
                u=alt
                break
        else:
            if residual<1.e-8:break
            raise ArithmeticError(("descent",style,h,k,slope,step,residual))
    else:raise ArithmeticError(("convergence",style,h,k,slope,step,residual))
    direction=-1. if slope<0 else 1.
    upper=(z>k)
    wet=np.sum(upper*dz)
    layer=float((u[upper]@dz[upper])/wet) if wet else None
    lc=float((u[~upper]@dz[~upper])/np.sum(dz[~upper]))
    energy=float(loss@(u*dz)+bed*u[0])
    assert energy>=0 and u.min()>=0
    return dict(speed=direction*(u@dz)/h,upper=None if layer is None else direction*layer,
            lower=direction*lc,peak=u.max(),minimum=u.min(),stress=bed,friction_power=energy,
            residual=residual,imbalance=abs(bed+loss@dz-driving*h)/max(driving*h,1.e-30),
            iterations=step)
