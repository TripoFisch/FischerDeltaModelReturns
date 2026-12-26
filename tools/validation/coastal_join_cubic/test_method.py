"""Manufactured geometry, conservation and sufficient-bound regressions."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from tools.validation.coastal_flux_e3.test_method import rectangle
from tools.validation.coastal_join_constraints.raw_method import ReferenceFields
from tools.validation.coastal_join_cubic.method import Constrained, bound_operators
from tools.validation.coastal_join_cubic.model import (
    CONVERT,
    SAMPLES,
    Correction,
    basis,
    derivatives,
)


def setup():
    xy, tri, join, sea = rectangle()
    # Opposite cell orientations deliberately exercise canonical/local edge reversal.
    tri[::2] = tri[::2, ::-1]
    m = Correction(xy, tri, 3+.1*xy[:, 0]+.2*xy[:, 1], join, sea)
    i = SimpleNamespace(model=m)
    i.edge_owner = np.array([o[0] for o in m.owners])
    i.edge_local = np.array([[int(np.flatnonzero(m.tri[o[0]] == v)[0]) for v in e] for o, e in zip(m.owners, m.edges)])
    i.other_owner = np.array([m.owners[k][1] for k in m.interior])
    i.other_local = np.array([[int(np.flatnonzero(m.tri[m.owners[k][1]] == v)[0]) for v in m.edges[k]] for k in m.interior])
    plan = json.loads((Path(__file__).parent/'plan.json').read_text())
    u = np.c_[.1+.01*xy[:, 0], .01*xy[:, 1]]
    fields = ReferenceFields((m.reference_depth, u), u)
    return m, Constrained(i, plan), fields


def moments(m, psi):
    a, b = m.edges[m.join].T
    sign = np.array([m.signs[k][0] for k in m.join])
    return sign*(psi[b]-psi[a]), sign*(psi[a]+psi[b]-psi[m.n+2*m.join]-psi[m.n+2*m.join+1])/2


def test_partition_derivatives_and_exact_cubic_cartesian():
    m, _, _ = setup()
    bary = np.random.default_rng(6).dirichlet([1, 1, 1], len(m.tri))
    g, h = derivatives(m.gradient, bary)
    np.testing.assert_allclose(basis(bary).sum(axis=-1), 1, atol=1e-14)
    np.testing.assert_allclose(g.sum(axis=-2), 0, atol=1e-14)
    np.testing.assert_allclose(h.sum(axis=-3), 0, atol=1e-14)
    # Degree-three nodal interpolation independently generates Bernstein controls.
    nodes = np.array([[1.,0,0],[0,1,0],[0,0,1],[2/3,1/3,0],[1/3,2/3,0],
                      [0,2/3,1/3],[0,1/3,2/3],[1/3,0,2/3],[2/3,0,1/3],[1/3]*3])
    pts = np.einsum('pi,tiv->tpv', nodes, m.xy[m.tri])
    x,y = pts.transpose(2,0,1)
    value = 7+2*x-3*y+.4*x*x+.7*x*y-.2*y*y+.3*x*x*y-.1*y**3
    local = np.linalg.solve(basis(nodes), value.T).T
    psi = np.zeros(m.dof_n)
    psi[m.dofs] = local
    q,dq = m.transport(psi, np.arange(len(m.tri)), bary)
    x,y = np.einsum('ti,tiv->tv',bary,m.xy[m.tri]).T
    expected = np.c_[-3+.7*x-.4*y+.3*x*x-.3*y*y, -2-.8*x-.7*y-.6*x*y]
    np.testing.assert_allclose(q,expected,atol=2e-12)
    np.testing.assert_allclose(np.trace(dq,axis1=-2,axis2=-1),0,atol=2e-14)


def test_reversed_edge_normals_and_exact_fixed_moments():
    m,c,_ = setup()
    target, first = np.array([-.1,.2,-.3]), np.array([.02,.01,-.01])
    psi=m.solve(target,first)+c.free@np.random.default_rng(1).normal(size=c.count)
    for actual,expected in zip(moments(m,psi),(target,first)):
        np.testing.assert_allclose(actual,expected,atol=1e-12)
    s,w=np.polynomial.legendre.leggauss(5)
    s,w=(s+1)/2,w/2
    for edge,(a,b) in enumerate(m.edges):
        traces=[]
        normal=np.array([m.xy[b,1]-m.xy[a,1],m.xy[a,0]-m.xy[b,0]])
        for owner in m.owners[edge]:
            la,lb=[int(np.flatnonzero(m.tri[owner]==v)[0]) for v in (a,b)]
            bary=np.eye(3)[la]*(1-s[:,None])+np.eye(3)[lb]*s[:,None]
            q,_=m.transport(psi,np.full(5,owner),bary)
            trace=q@normal
            traces.append(trace)
            np.testing.assert_allclose(trace@w,psi[b]-psi[a],atol=1e-12)
            np.testing.assert_allclose(trace@(w*(2*s-1)),(psi[a]+psi[b]-psi[m.n+2*edge]-psi[m.n+2*edge+1])/2,atol=1e-12)
        if len(traces)==2:
            np.testing.assert_allclose(*traces,atol=1e-12)
        if edge in m.land:
            np.testing.assert_allclose(traces[0],0,atol=1e-12)


def test_sparse_bernstein_bounds_reconstruct_direct_dense_fields():
    m,c,fields=setup()
    psi=np.random.default_rng(9).normal(size=m.dof_n)
    operators=bound_operators(c.inputs,fields)
    bounds=[np.linalg.norm((a@psi).reshape(b.shape)+b,axis=1).max() for a,b in operators]
    bary=np.random.default_rng(12).dirichlet([1,1,1],(len(m.tri),501))
    ids=np.arange(len(m.tri))[:,None]
    q,dq=m.transport(psi,ids,bary)
    h,u=fields
    hh=np.sum(h[m.tri][:,None,:]*bary,axis=-1)
    uu=np.einsum('tiv,tpi->tpv',u[m.tri],bary)
    dh=np.einsum('ti,tiv->tv',h[m.tri],m.gradient)
    du=np.einsum('tiv,tij->tvj',u[m.tri],m.gradient)
    velocity=uu+q/hh[...,None]
    gradient=du[:,None]+dq/hh[...,None,None]-q[...,None]*dh[:,None,None,:]/hh[...,None,None]**2
    assert np.linalg.norm(velocity,axis=-1).max() <= bounds[0]+1e-12
    assert np.linalg.norm(gradient,axis=(-2,-1)).max() <= bounds[1]+1e-12
    qs,dqs=m.transport(psi,np.arange(len(m.tri))[:,None],SAMPLES[None])
    hs=h[m.tri]@SAMPLES.T
    us=np.einsum('tiv,pi->tpv',u[m.tri],SAMPLES)
    vn=np.einsum('pq,tqv->tpv',CONVERT,us*hs[...,None]+qs)/(hs@CONVERT.T)[...,None]
    op,offset=operators[0]
    np.testing.assert_allclose((op@psi).reshape(offset.shape)+offset,vn.reshape(-1,2),atol=2e-14)
    gn=du[:,None]*hs[...,None,None]**2+dqs*hs[...,None,None]-qs[...,None]*dh[:,None,None,:]
    gn=np.einsum('pq,tqvw->tpvw',CONVERT,gn)/(hs**2@CONVERT.T)[...,None,None]
    op,offset=operators[1]
    np.testing.assert_allclose((op@psi).reshape(offset.shape)+offset,gn.reshape(-1,4),atol=3e-14)


def test_zero_mismatch_and_impossible_speed_status():
    m,c,fields=setup()
    zero=np.zeros(m.dof_n)
    result,receipt=c.solve([(fields,zero,1)],zero)
    assert receipt['success'] and receipt['status']=='unconstrained_admissible'
    np.testing.assert_array_equal(result,0)
    lift=m.solve(np.array([100.,100.,100.]),np.zeros(3))
    _,receipt=c.solve([(fields,lift,1)],lift)
    assert not receipt['success']


def test_feasible_forced_transport_and_quadratic_time_moments():
    m,c,fields=setup()
    target=np.array([-.01,.02,-.03])
    first=np.array([.002,.001,-.001])
    left=m.solve(target,first)
    right=m.solve(target*2,first*.7)
    middle=m.solve(target*.8,first*1.2)
    bubble=middle-.5*(left+right)
    for fraction in (.25,.5,.75):
        psi=(1-fraction)*left+fraction*right+4*fraction*(1-fraction)*bubble
        for actual,a,b,mid in zip(moments(m,psi),moments(m,left),moments(m,right),moments(m,middle)):
            expected=(1-fraction)*a+fraction*b+4*fraction*(1-fraction)*(mid-.5*(a+b))
            np.testing.assert_allclose(actual,expected,atol=1e-13)
    value,receipt=c.solve([(fields,left,1)],left)
    assert receipt['success']
    for actual,expected in zip(moments(m,left+c.free@value),(target,first)):
        np.testing.assert_allclose(actual,expected,atol=1e-12)


def test_equivalent_energy_scaling_preserves_cones_objective_and_zero_case():
    m,c,fields=setup()
    lift=m.solve(np.array([-.1,.2,-.3]),np.array([.02,.01,-.01]))
    energy=m.correction_energy(lift)
    np.testing.assert_allclose(energy,lift@(m.stiffness@lift),rtol=1e-12)
    np.testing.assert_allclose(m.correction_energy(lift+1024),energy,rtol=1e-11)
    scale=np.sqrt(energy)
    rng=np.random.default_rng(832)
    y=rng.normal(size=c.count)
    x=scale*y
    q=np.asarray(c.free.T@(m.stiffness@lift)).ravel()
    np.testing.assert_allclose(.5*x@(c.energy@x)+q@x,scale**2*(.5*y@(c.energy@y)+(q/scale)@y),rtol=1e-14)
    for op,offset in bound_operators(c.inputs,fields):
        a=op@c.free
        np.testing.assert_allclose(a@x+op@lift+offset.ravel(),(scale*a)@y+op@lift+offset.ravel(),atol=1e-13)
    c.plan['numerical_repair']={'scale':'sqrt minimum lift energy'}
    zero=np.zeros(m.dof_n)
    assert m.correction_energy(zero)==0
    value,receipt=c.solve([(fields,zero,1)],zero)
    assert receipt['success']
    np.testing.assert_array_equal(value,0)
