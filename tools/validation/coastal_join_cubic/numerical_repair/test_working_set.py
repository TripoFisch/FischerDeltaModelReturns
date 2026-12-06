"""Exact analytic cases for monotone constraint generation and full KKT checks."""

import clarabel
import numpy as np
from scipy import sparse

from tools.validation.coastal_join_cubic.numerical_repair.working_set import (
    ConeLayout,
    certificate,
    solve,
)


def settings():
    value = clarabel.DefaultSettings()
    value.verbose = False
    value.max_threads = 1
    value.tol_gap_abs = value.tol_gap_rel = value.tol_feas = 1e-9
    return value


def problem():
    energy = sparse.csc_matrix([[2.0, 1.0], [1.0, 2.0]])
    linear = np.array([-6.0, -6.0])
    matrix = sparse.csc_matrix([[0.0, 0.0], [-1.0, 0.0], [0.0, 0.0], [0.0, -1.0]])
    rhs = np.array([50.5, 49.5, 51.125, 48.875])
    cones = [clarabel.SecondOrderConeT(2), clarabel.SecondOrderConeT(2)]
    return energy, linear, matrix, rhs, cones


def test_omitted_cone_is_added_and_full_optimum_is_certified():
    args = problem()
    result = solve(*args, settings())
    assert str(result.status) == "Solved" and result.working_set["accepted"]
    trace = result.working_set["rounds"]
    assert trace[0]["selected_cones"] == [0]
    assert trace[0]["new_violations"] == [1]
    assert trace[1]["selected_cones"] == [0, 1]
    assert trace[-1]["full_certificate"]["pass"]
    np.testing.assert_allclose(result.x, [1.0, 2.25], atol=2e-8)
    full = clarabel.DefaultSolver(
        sparse.triu(args[0], format="csc"), *args[1:], settings()
    ).solve()
    assert str(full.status) == "Solved"
    np.testing.assert_allclose(result.x, full.x, atol=2e-8)


def test_separation_limit_cannot_admit_reduced_solved_status():
    result = solve(*problem(), settings(), maximum_rounds=1)
    assert str(result.status) == "Solved"
    assert not result.working_set["accepted"]
    assert result.working_set["reason"] == "separation_limit"
    assert result.working_set["rounds"][-1]["new_violations"] == [1]


def test_full_certificate_rejects_omitted_violation_and_bad_dual():
    energy, linear, matrix, rhs, _ = problem()
    layout = ConeLayout([2, 2])
    x = np.array([1.0, 2.5])
    slack = rhs - matrix @ x
    bad = certificate(
        energy, linear, matrix, rhs, layout, x, slack, np.zeros(4), settings()
    )
    assert not bad["pass"] and bad["actual_guarded_cone_violation"] > 0.24
    result = solve(*problem(), settings())
    bad_dual = certificate(
        energy, linear, matrix, rhs, layout, result.x, result.s, -result.z, settings()
    )
    assert not bad_dual["pass"] and bad_dual["normalized_dual_cone_violation"] > 1e-9


def test_infeasible_original_problem_stays_rejected():
    energy, linear = sparse.eye(1, format="csc"), np.zeros(1)
    matrix = sparse.csc_matrix([[0.0], [-1.0], [0.0], [-1.0]])
    rhs = np.array([50.5, 49.5, 49.0, -51.0])  # x<=1 and x>=2
    result = solve(
        energy, linear, matrix, rhs, [clarabel.SecondOrderConeT(2)] * 2, settings()
    )
    assert str(result.status) != "Solved" and not result.working_set["accepted"]


def test_inactive_constraints_have_zero_padded_dual_and_full_slack():
    energy, linear, matrix, rhs, cones = problem()
    matrix = sparse.vstack(
        [matrix, sparse.csc_matrix([[0.0, 0.0], [-1.0, -1.0]])], format="csc"
    )
    rhs = np.r_[rhs, 100.0, 0.0]
    cones += [clarabel.SecondOrderConeT(2)]
    result = solve(energy, linear, matrix, rhs, cones, settings())
    assert result.working_set["accepted"]
    assert all(2 not in row["selected_cones"] for row in result.working_set["rounds"])
    np.testing.assert_array_equal(result.z[-2:], 0.0)
    np.testing.assert_array_equal(result.s[-2:], (rhs - matrix @ result.x)[-2:])


def test_unconstrained_feasible_problem_uses_actual_solved_status():
    energy = sparse.eye(1, format="csc")
    result = solve(
        energy,
        np.zeros(1),
        sparse.csc_matrix([[0.0], [1.0]]),
        np.array([1.0, 0.0]),
        [clarabel.SecondOrderConeT(2)],
        settings(),
    )
    assert str(result.status) == "Solved" and result.working_set["accepted"]
    assert result.working_set["rounds"][0]["selected_cones"] == []
    np.testing.assert_array_equal(result.x, 0.0)
