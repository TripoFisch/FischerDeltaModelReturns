"""Exact product quadrature and cell-integrated constraints, independent of scores."""
import importlib.util
from pathlib import Path
import numpy as np
import pytest

pytest.importorskip('scipy')
path=Path(__file__).resolve().parents[2]/'tools/validation/coastal_currents_e2/feasibility.py'
spec=importlib.util.spec_from_file_location('coastal_e2_feasibility',path)
model=importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def test_exact_depth_velocity_product_satisfies_divergence_theorem():
    xy=np.array([[0.,0.],[3.,0.],[3.,2.],[0.,2.]])
    tri=np.array([[0,1,2],[0,2,3]])
    h=np.array([1.,2.,4.,3.])
    uv=np.array([.2,-.4,.3,.5,.7,-.2,.4,-.1])
    cells,mass,area,_=model.cell_matrix(xy,tri,h)
    edges,_=model.boundary(xy,tri)
    outer=model.edge_matrix(xy,tri,h,edges)
    assert (cells@uv).sum()==pytest.approx((outer@uv).sum(),abs=1e-13)
    assert mass.sum()==pytest.approx(np.sum(area*h[tri].mean(axis=1)))
    # Exact edge integral has covariance beyond mean(H)*mean(u).
    bottom=model.edge_matrix(xy,tri,h,[[0,1]])@uv
    assert bottom[0]==pytest.approx(-3*((2*1+2)*.7+(1+2*2)*(-.2))/6)
    assert bottom[0]!=pytest.approx(-3*1.5*(.7-.2)/2)


def test_uniform_thickness_constant_velocity_has_zero_local_divergence():
    xy=np.array([[0.,0.],[3.,0.],[3.,2.],[0.,2.]])
    tri=np.array([[0,1,2],[0,2,3]])
    matrix,_,_,_=model.cell_matrix(xy,tri,np.full(4,2.))
    np.testing.assert_allclose(matrix@np.r_[np.full(4,.6),np.full(4,-.2)],0,atol=1e-14)
