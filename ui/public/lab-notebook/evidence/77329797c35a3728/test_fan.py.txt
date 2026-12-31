"""Manufactured transport invariants independent of PORTS observations."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fan import component, relax, Space


def toy():
    xy = np.array([[0.,0.],[1.,0.],[1.,1.],[0.,1.],[.5,.5]])
    tri = np.array([[0,1,4],[2,1,4],[2,3,4],[0,3,4]])
    return xy, tri


def test_shared_edge_flux_and_nonzero_transfer():
    xy,tri = toy()
    for free in (False,True):
        space = Space(tri,xy,free)
        values = np.arange(space.size)[None,:]+1
        budget = space.check(values)
        assert budget["jump_m2s"] < 1.e-10
        assert budget["balance_m3s"] < 1.e-10
        assert budget["exterior_m2s"] < 1.e-10
        assert (budget["internal_m3s"] > 1.e-8) == free


def test_isolated_corner_does_not_connect():
    _,tri = toy()
    assert component(tri,0,{0,2}) == [0]
    assert component(tri,0,{1,2,3}) == []
    assert component(tri,0,{0,1,2}) == [0,1,2]


def test_relaxation_stops_with_zero_carrier():
    xy,tri = toy()
    s = Space(tri,xy,True)
    instant = np.ones((4,s.size))
    h = np.full((4,len(xy)),5.)
    u = np.ones((4,len(xy),2))
    u[2] = 0.
    u[3] = -1.
    result = relax(instant,tri,np.ones(len(tri)),h,u,60)
    assert (result[0] == 0.).all() and (result[1] > 0.).all()
    np.testing.assert_array_equal(result[1],result[2])
    assert (result[3] > result[2]).all() and (result[3] < 1.).all()
    s.check(result)
