"""Tidal surfaces coupled through bidirectional, dissipative links and the river pressure graph."""
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

import wet
from shear import G,DT
from generate_wet import run


OPTIONS = ("plan","separate","connected","short","long","full","subtidal","spread")
FT = .3048
ACRE = 4046.8564224


def geometry(net,ids,mode):
    fraction = np.array([.25,.75]) if mode=="spread" else np.array([.5,.5])
    below = np.array([1061.,180.])
    tidal = np.array([191.,96.])
    active = below + tidal*((4.3-2.5)/(6.5-2.5))
    if mode=="full":
        active = np.array([1312.,294.])
    if mode=="subtidal":
        active = below
    surface = active*ACRE
    width = np.array([531.,394.,395.])*FT
    sides = np.array([2.,2.,0.])
    depth = (4.3+np.array([4.6,4.,4.]))*FT
    section = (width+sides*depth)*depth
    radius = section/(width+2*depth*np.sqrt(1+sides**2))
    length = .5*np.sqrt(surface)
    length = np.r_[length,length.sum()]
    if mode=="short":
        length = width
    if mode=="long":
        length *= 2
    n = np.r_[net["n"][ids],net["n"][ids].mean()]
    inertia = length/(G*section*DT)
    resistance = (length*n*n/radius**(4./3.) + 1./(2.*G))/section**2
    count = 2 if mode=="separate" else 3
    return fraction,surface,inertia[:count],resistance[:count]


def current(matrix,drag,rhs,initial):
    """The condensed inertia plus pressure matrix is positive definite."""
    x = initial.copy()
    for n in range(25):
        residual = matrix@x + drag*x*abs(x) - rhs
        if abs(residual).max()<1.e-11:
            return x,n+1
        derivative = matrix+np.diag(2.*drag*abs(x))
        x -= np.linalg.solve(derivative,residual)
    raise RuntimeError("Nonconvergent passage step")


def advance(net,stage,picks,locations,mode):
    assert mode in OPTIONS
    ids = np.array([list(net["codes"]).index(c) for c in (389,390)])
    frac,area,inertia,drag = geometry(net,ids,mode)
    if mode=="plan":
        return wet.advance(net,stage,picks,locations,mode,(frac,area))
    graph,mass,free,cap,m,r = wet.network(net,ids,frac)
    # Last four rows are two river access points and two wetland levels.
    B = sparse.vstack([graph,sparse.csr_matrix((2,len(m)))],format="csr")
    C = np.r_[mass,0.,0.,area/DT]
    F = np.zeros((len(C),len(inertia)))
    F[-4:,:2] = [[1,0],[0,1],[-1,0],[0,-1]]
    if len(inertia)==3:
        F[-2:,2] = [1,-1]
    D = B.T.tocsr()
    a = 1./(m+r)
    solve = splu((B@sparse.diags(a)@D+sparse.diags(C)).tocsc()).solve
    response = solve(F)
    small = np.diag(inertia)+F.T@response
    assert np.linalg.eigvalsh(small).min()>0.
    assert np.isfinite(stage).all()
    datum = stage[:,:,0]*(1-frac)+stage[:,:,1]*frac
    level,flow = np.zeros_like(C),np.zeros_like(m)
    level[-2:] = datum[0]
    initial = .5*(C*level)@level
    x = np.zeros_like(inertia)
    imposed = np.zeros_like(x)
    storage = np.zeros(2)
    minimum,maximum = storage.copy(),storage.copy()
    peak = np.zeros_like(x)
    h,delta = np.zeros(len(free)),np.zeros(len(free))
    u,v = net["start"][picks],net["end"][picks]
    split = np.flatnonzero(np.isin(picks,ids))
    arm = np.array([list(ids).index(picks[j]) for j in split],dtype=int)
    f = locations[split]
    at = frac[arm]
    idx = picks.copy()
    after = f>=at
    idx[split[after]] = len(cap)+arm[after]
    fields = np.empty(((len(stage)-1)//3,len(picks),2))
    closure = head = max_head = work = friction = damping = 0.
    iterations = 0
    for i in range(1,len(stage)):
        imposed[:2] = datum[i]
        memory = a*m*flow
        base = solve(C*level-B@memory)
        trial,n = current(small,drag,inertia*x+imposed+F.T@base,x)
        iterations = max(iterations,n)
        now = base-response@trial
        slope = D@now
        updated = memory+a*slope
        dh,dq,dx = now-level,updated-flow,trial-x
        closure = max(closure,abs(C*dh+B@updated+F@trial).max())
        residual = inertia*dx+drag*trial*abs(trial)-F.T@now-imposed
        head = max(head,abs(residual).max(),abs(m*dq+r*updated-slope).max())
        max_head = max(max_head,abs(now[:-2]).max())
        storage -= DT*(F[-2:]@trial)
        minimum = np.minimum(minimum,storage)
        maximum = np.maximum(maximum,storage)
        peak = np.maximum(peak,abs(trial))
        work += imposed@trial
        friction += (r*updated)@updated+drag@(abs(trial)**3)
        damping += .5*((m*dq)@dq+(C*dh)@dh+(inertia*dx)@dx)
        if i%3==0:
            h[free],delta[free] = now[:-4],dh[:-4]
            correction = updated[idx]+cap[picks]/DT*((1-locations)*delta[u]-locations*delta[v])
            pressure = (1-locations)*h[u]+locations*h[v]
            mid = now[-4:-2][arm]
            pressure[split] = np.where(after,mid+(h[v[split]]-mid)*(f-at)/(1-at),
                                       h[u[split]]+(mid-h[u[split]])*f/at)
            fields[i//3-1,:,0] = correction
            fields[i//3-1,:,1] = pressure
        level,flow,x = now,updated,trial
    end = .5*((m*flow)@flow+(C*level)@level+(inertia*x)@x)
    energy = abs(work-(end-initial)-friction-damping)/max(1.,abs(work),abs(end-initial),friction)
    volume = area*(level[-2:]-datum[0])
    err = float(abs(volume-storage).max())
    assert closure<1.e-7 and head<1.e-8 and err<1.e-4
    assert friction>=0. and energy<1.e-8 and np.isfinite(fields).all()
    return fields,dict(continuity=closure,momentum=head,volume_error=err,balance=energy,
                       peak_head=max_head,peak_flow=peak.tolist(),min_volume=minimum.tolist(),
                       max_volume=maximum.tolist(),net_volume=storage.tolist(),dissipation=friction,
                       max_iterations=iterations,area=area.tolist(),inertia=inertia.tolist(),drag=drag.tolist())


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]),options=OPTIONS,solve=advance)
