"""Tidal storage attached to two interior points of a 553-channel pressure solve."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from shear import incidence,coefficients,DT

AREA = 1609*4046.8564224
OPTIONS = ("static","both","upper","lower","spread","restricted")


def scenario(mode):
    assert mode in OPTIONS
    fractions = (.25,.75) if mode=="spread" else (.5,.5)
    active = {"static":(0.,0.), "upper":(1.,0.), "lower":(0.,1.),
              "restricted":(.25,.25)}.get(mode,(.5,.5))
    return np.array(fractions),np.array(active)*AREA


def network(net,ids,frac):
    """Subdivide axial momentum while retaining existing end-node storage."""
    B,mass,free,cap = incidence(net)
    n,e = B.shape
    ends = net["end"][ids]
    assert free[net["start"][ids]].all() and free[ends].all()
    m,r,_,_ = coefficients(net)
    graph = sparse.block_diag([B,sparse.csc_matrix((2,2))],format="lil")
    for k,j in enumerate(ids):
        node = np.searchsorted(np.flatnonzero(free),ends[k])
        assert graph[node,j]==-1
        graph[node,j] = 0.
        graph[n+k,j] = -1.
        graph[n+k,e+k] = 1.
        graph[node,e+k] = -1.
    def split(vector):
        new = np.r_[vector,vector[ids]*(1-frac)]
        new[ids] *= frac
        return new
    return graph.tocsr(),mass,free,cap,split(m),split(r)


def advance(net,stage,picks,locations,mode,custom=None):
    ids = np.array([list(net["codes"]).index(c) for c in (389,390)])
    frac,area = scenario(mode) if custom is None else custom
    assert stage.shape[1:]==(2,2) and (len(stage)-1)%3==0
    assert np.isfinite(stage).all()
    B,mass,free,cap,m,r = network(net,ids,frac)
    C = np.r_[mass,area/DT]
    D = B.T.tocsr()
    a = 1./(m+r)
    solve = splu((B@sparse.diags(a)@D + sparse.diags(C)).tocsc()).solve
    # The archive stores channel-end levels. Start the additional basins at
    # the interpolated local level so they have no initial surplus or deficit.
    datum = stage[:,:,0]*(1-frac)+stage[:,:,1]*frac
    level,flow = np.zeros_like(C),np.zeros_like(m)
    h,dh = np.zeros(len(free)),np.zeros(len(free))
    u,v = net["start"][picks],net["end"][picks]
    is_split = np.where(np.isin(picks,ids))[0]
    arm = np.array([list(ids).index(picks[p]) for p in is_split],dtype=int)
    x = locations[is_split]
    dist = frac[arm]
    hyd = picks.copy()
    after = x>=dist
    hyd[is_split[after]] = len(cap)+arm[after]
    assert np.all((locations>=0.) & (locations<=1.))
    fields = np.empty(((len(stage)-1)//3,len(picks),2))
    peak = np.zeros(2)
    storage = np.zeros(2)
    minimum,maximum = storage.copy(),storage.copy()
    closure = head = work = friction = damp = max_head = 0.
    for i in range(1,len(stage)):
        rhs = C*level
        imposed = -(area/DT)*(datum[i]-datum[i-1])
        rhs[-2:] += imposed
        memory = a*m*flow
        now = solve(rhs - B@memory)
        slope = D@now
        current = memory + a*slope
        step = now-level
        accel = current-flow
        continuity = C*step + B@current
        continuity[-2:] -= imposed
        closure = max(closure,abs(continuity).max())
        head = max(head,abs(m*accel+r*current-slope).max())
        max_head = max(max_head,abs(now).max())
        inflow = C[-2:]*step[-2:]-imposed
        storage += DT*inflow
        minimum = np.minimum(minimum,storage)
        maximum = np.maximum(maximum,storage)
        peak = np.maximum(peak,abs(inflow))
        work += now[-2:]@imposed
        friction += (r*current)@current
        damp += .5*((m*accel)@accel + (C*step)@step)
        if i%3==0:
            h[free],dh[free] = now[:-2],step[:-2]
            # The intervening point flux changes discharge downstream of
            # the opening only. Existing storage is distributed along the
            # reach, preserving the original no-intervention projection.
            correction = current[hyd]+cap[picks]/DT*((1-locations)*dh[u]-locations*dh[v])
            pressure = (1-locations)*h[u]+locations*h[v]
            mid = now[-2:][arm]
            pressure[is_split] = np.where(after,
                mid+(h[v[is_split]]-mid)*(x-dist)/(1-dist),
                h[u[is_split]]+(mid-h[u[is_split]])*x/dist)
            fields[i//3-1,:,0] = correction
            fields[i//3-1,:,1] = pressure
        level,flow = now,current
    end = .5*((m*flow)@flow + (C*level)@level)
    energy = abs(work-end-friction-damp)/max(1.,abs(work))
    volume = area*(datum[-1]+level[-2:]-datum[0])
    volume_error = float(abs(storage-volume).max())
    assert closure<1.e-7 and head<1.e-8 and volume_error<1.e-4
    assert energy<1.e-8 and np.isfinite(fields).all()
    if mode=="static":
        assert abs(fields).max()<1.e-7
    return fields,dict(continuity=closure,momentum=head,volume_error=volume_error,balance=energy,
                       peak_head=max_head,peak_flow=peak.tolist(),min_volume=minimum.tolist(),
                       max_volume=maximum.tolist(),net_volume=storage.tolist(),dissipation=friction)
