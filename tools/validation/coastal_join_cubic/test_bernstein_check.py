from tools.validation.coastal_join_cubic.bernstein_check import (
    verify,
    verify_edge_moments,
)


def test_independent_rational_convex_hull_and_cartesian_gradient():
    assert verify()["positive_rational_weights"]


def test_cubic_edge_moments_and_orientation():
    verify_edge_moments()
