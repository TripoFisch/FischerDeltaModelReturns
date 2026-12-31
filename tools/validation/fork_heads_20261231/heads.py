"""Velocity-head corrections at open forks in a full pressure perturbation graph."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

from shear import DT, G, incidence, coefficients


OPTIONS = ("static", "energy", "merge", "scatter", "near", "far", "mean", "forks")


def angles(survey, code, mode):
    """One incoming axis points toward the meeting, other axes point away."""
    scale = {"near":0, "far":2}.get(mode,1)
    degrees = []
    for name, arms in zip(("SUT","SSS","GES"), code, strict=True):
        item = survey[name]
        assert item["incoming"] == arms[0]
        degrees.append([180., *[item["deflection"][str(j)][scale] for j in arms[1:]]])
    rad = np.deg2rad(degrees)
    return np.stack((np.cos(rad),np.sin(rad)),axis=2)


def local(flux, area, direction, mode):
    """Return static pressure offsets and nonnegative dissipated specific head."""
    speed = flux/area
    kinetic = speed**2/(2.*G)
    if mode == "static":
        return np.zeros_like(kinetic), np.zeros_like(kinetic)
    if mode == "energy":
        return -kinetic, np.zeros_like(kinetic)
    velocity = speed[:, :, None]*direction
    supply = np.maximum(-flux, 0.)
    mixed = (velocity*supply[:, :, None]).sum(axis=1) / supply.sum(axis=1)[:, None].clip(min=1.e-30)
    loss = ((velocity-mixed[:, None, :])**2).sum(axis=2)/(2.*G)
    if mode == "merge":
        loss[flux>=0.] = 0.
    if mode == "forks":
        loss[2] = 0.
        kinetic[2] = 0.
    return -kinetic - np.sign(flux)*loss, loss


def advance(net,q,picks,branches,model_area,direction,mode,closure=local):
    """Use signed endpoint water from the control run, never measured discharge."""
    assert mode in OPTIONS
    B, mass, free, cap = incidence(net)
    D = B.T.tocsr()
    m,r,_,_ = coefficients(net)
    a = 1./(m+r)
    solve = splu((sparse.diags(mass) + B @ sparse.diags(a) @ D).tocsc()).solve
    channels = branches.ravel()
    sign = np.tile([-1.,1.,1.],len(branches))
    nodes = np.where(sign>0, net["start"][channels], net["end"][channels])
    assert free[nodes].all()
    index = np.searchsorted(np.flatnonzero(free),nodes)
    assert (index.reshape(-1,3) == index[::3,None]).all()
    # Condense the entire pressure response to just the three endpoint
    # pressures per junction. Channel 419 links two of these junctions.
    F = np.zeros((len(m),len(channels)))
    F[channels,np.arange(len(channels))] = sign
    dh = solve(-B @ (a[:,None]*F))
    dq = a[:,None]*(F + D@dh)
    c = cap[channels]/DT
    small = sign[:,None]*dq[channels] + c[:,None]*dh[index]
    old = np.zeros_like(mass)
    flow = np.zeros_like(m)
    h,delta = np.zeros(len(free)),np.zeros(len(free))
    out = np.empty(((len(q)-1)//3,len(picks),2))
    u,v = net["start"][picks],net["end"][picks]
    assert (len(q)-1)%3 == 0 and q.shape == model_area.shape
    assert np.isfinite(q).all() and np.isfinite(model_area).all() and np.min(model_area)>0
    sections = model_area if mode!="mean" else np.broadcast_to(net["area"][branches],q.shape)
    cont = force = close = balance = maximum = 0.
    diss = np.zeros(len(branches))
    count = 0
    for i in range(1,len(q)):
        memory = a*m*flow
        free_head = solve(mass*old - B @ memory)
        free_flow = memory + a*(D@free_head)
        opening = q[i].ravel() + sign*free_flow[channels] + c*(free_head[index]-old[index])
        offset = np.zeros(len(channels))
        for step in range(80):
            entry = (opening + small@offset).reshape(-1,3)
            response,loss = closure(entry,sections[i],direction,mode)
            error = abs(response.ravel()-offset).max()
            if error < 1.e-12:
                break
            offset = response.ravel()
        else:
            raise RuntimeError((i,mode,error))
        count = max(count,step+1)
        level = free_head + dh@offset
        updated = free_flow + dq@offset
        computed = q[i].ravel()+sign*updated[channels]+c*(level[index]-old[index])
        close = max(close,abs(computed-entry.ravel()).max())
        cont = max(cont,abs(mass*(level-old)+B@updated).max())
        accel = m*(updated-flow)+r*updated-D@level-F@offset
        force = max(force,abs(accel).max(),error)
        maximum = max(maximum,abs(offset).max())
        mask = slice(0,2) if mode == "forks" else slice(None)
        if mode!="static":
            head = (entry/sections[i])**2/(2.*G)+offset.reshape(-1,3)
            lost = (abs(entry)*loss).sum(axis=1)
            assert np.min(lost)>=0.
            balance = max(balance,abs((entry*head).sum(axis=1)[mask]+lost[mask]).max())
            diss += lost
        if i%3 == 0:
            h[free], delta[free] = level, level-old
            out[i//3-1,:,0] = updated[picks]+.5*cap[picks]/DT*(delta[u]-delta[v])
            out[i//3-1,:,1] = .5*(h[u]+h[v])
        old,flow = level,updated
    assert max(cont,close)<1.e-7 and max(balance,force)<1.e-8
    assert np.isfinite(out).all()
    if mode=="static":
        assert abs(out).max()<1.e-10
    return out,dict(node=cont,end_flux=close,pressure=force,power=balance,
                    max_offset=maximum,max_iteration=count,mean_loss=(diss/(len(q)-1)).tolist(),
                    max_abs_change=abs(out).max(axis=(0,1)).tolist())
