"""Analytic geometry, reversal, missing-support and field-operator checks."""
import importlib.util
from pathlib import Path
import numpy as np
import pytest

p=Path(__file__).resolve().parents[2]/"tools/validation/interface_budget/model.py"
s=importlib.util.spec_from_file_location("interface_budget_model",p)
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)


def test_linear_scalar_depth_product_is_integrated_exactly():
    # Unit right triangle: h=1+x, C=2+y; integral=1+1/3+1/6+1/24.
    v,c=m.wet_integrals([0,1,0],[0,0,1],[[0,1,2]],[1,2,1],[2,2,3])
    assert v[0]==pytest.approx(2/3)
    assert c[0]==pytest.approx(37/24)


def test_partial_wet_triangle_retains_only_positive_depth():
    # h=1-2x-2y; wet subtriangle area1/8, mean depth1/3.
    v,c=m.wet_integrals([0,1,0],[0,0,1],[[0,1,2]],[1,-1,-1],[6,6,6])
    assert v[0]==pytest.approx(1/24)
    assert c[0]==pytest.approx(1/4)


def test_scalar_increment_changes_inventory_without_changing_water():
    args=([0,1,0],[0,0,1],[[0,1,2]],[2,2,2])
    v,a=m.wet_integrals(*args,[10,10,10]);w,b=m.wet_integrals(*args,[12,12,12])
    assert np.array_equal(v,w)
    assert (b-a)[0]==pytest.approx(2)


def test_reversals_are_split_before_edge_summation():
    r=m.signed_integrals([0,4],[[2,-2],[-2,2]])
    assert r["outward"]==pytest.approx(4)
    assert r["inward"]==pytest.approx(4)
    assert r["net_outward"]==pytest.approx(0)


def test_missing_or_long_interval_is_never_filled():
    r=m.signed_integrals([0,3600,7200,14400],[1,np.nan,1,1])
    assert r["covered_seconds"]==0
    assert r["excluded_intervals"]==3


def test_rotated_vectors_have_perfect_complex_magnitude_but_wrong_direction():
    r=m.vector_scores(np.array([1,2,1j]),1j*np.array([1,2,1j]))
    assert r["complex_correlation"]==pytest.approx(1)
    assert r["veering_degrees"]==pytest.approx(90)
    assert r["direction_mae_degrees"]==pytest.approx(90)


def test_nonfinite_inventory_or_unmatched_vector_support_fails():
    with pytest.raises(ValueError):m.wet_integrals([0,1,0],[0,0,1],[[0,1,2]],[1,1,1],[1,np.nan,1])
    with pytest.raises(ValueError):m.vector_scores([1,np.nan],[1,1])
