"""Monotone SOC constraint generation with a full-problem KKT certificate.

All omitted constraints are evaluated after every solve. No constraint is
discarded once inserted. The physical cone model, objective and numerical
settings are supplied unchanged by the original cubic construction.
"""

from __future__ import annotations

import time
from types import SimpleNamespace

import clarabel
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve


class ConeLayout:
    def __init__(self, dimensions):
        self.dimensions = np.asarray(dimensions, dtype=int)
        self.starts = np.r_[0, np.cumsum(self.dimensions)]
        self.groups = []
        for dim in sorted(set(self.dimensions)):
            ids = np.flatnonzero(self.dimensions == dim)
            indices = self.starts[ids, None] + np.arange(dim)[None]
            self.groups.append((ids, indices))

    def violations(self, vector):
        """Positive iff a block lies outside its original second-order cone."""
        result = np.empty(len(self.dimensions))
        for ids, indices in self.groups:
            block = np.asarray(vector)[indices]
            result[ids] = np.linalg.norm(block[:, 1:], axis=1) - block[:, 0]
        return result

    def selected_rows(self, selected):
        return (
            np.concatenate(
                [np.arange(self.starts[k], self.starts[k + 1]) for k in selected]
            )
            if len(selected)
            else np.empty(0, dtype=int)
        )


def certificate(energy, linear, matrix, rhs, layout, x, slack, dual, settings):
    """Reconstruct the original problem, not the reduced solver's scaling.

    Euclidean residual denominators and gap formula follow Clarabel 0.11.1
    default/info.rs, after undoing solver equilibration/homogenization. The
    additional explicit primal/dual cone tests prevent cancellation or a large
    full-row denominator from hiding an invalid cone block.
    """
    px, ax, atz = energy @ x, matrix @ x, matrix.T @ dual
    equation, stationarity = ax + slack - rhs, px + linear + atz
    actual = rhs - ax
    primal = float(0.5 * x @ px + linear @ x)
    dual_objective = float(-0.5 * x @ px - rhs @ dual)
    gap = abs(primal - dual_objective)
    primal_scale = max(
        1.0, np.linalg.norm(rhs) + np.linalg.norm(x) + np.linalg.norm(slack)
    )
    dual_scale = max(
        1.0, np.linalg.norm(linear) + np.linalg.norm(x) + np.linalg.norm(dual)
    )
    rp, rd = (
        float(np.linalg.norm(equation) / primal_scale),
        float(np.linalg.norm(stationarity) / dual_scale),
    )
    absolute_violation = layout.violations(actual)
    slack_violation = layout.violations(slack)
    dual_violation = layout.violations(dual)
    cone_scales = np.empty(len(layout.dimensions))
    slack_scales = cone_scales.copy()
    dual_scales = cone_scales.copy()
    complementarity = cone_scales.copy()
    for ids, indices in layout.groups:
        cone_scales[ids] = np.maximum(1.0, np.linalg.norm(actual[indices], axis=1))
        slack_scales[ids] = np.maximum(1.0, np.linalg.norm(slack[indices], axis=1))
        dual_scales[ids] = np.maximum(1.0, np.linalg.norm(dual[indices], axis=1))
        complementarity[ids] = np.sum(slack[indices] * dual[indices], axis=1)
    normalized_cone = float(
        np.maximum(absolute_violation, 0).max(initial=0)
        if not len(cone_scales)
        else np.max(np.maximum(absolute_violation, 0) / cone_scales)
    )
    normalized_dual = float(
        np.max(np.maximum(dual_violation, 0) / dual_scales, initial=0)
    )
    normalized_slack = float(
        np.max(np.maximum(slack_violation, 0) / slack_scales, initial=0)
    )
    relative_gap = gap / max(1.0, min(abs(primal), abs(dual_objective)))
    passed = (
        rp < settings.tol_feas
        and rd < settings.tol_feas
        and (gap < settings.tol_gap_abs or relative_gap < settings.tol_gap_rel)
        and normalized_cone < settings.tol_feas
        and normalized_dual < settings.tol_feas
        and normalized_slack < settings.tol_feas
    )
    return {
        "pass": bool(passed),
        "primal_residual": rp,
        "dual_residual": rd,
        "primal_residual_l2_numerator": float(np.linalg.norm(equation)),
        "primal_residual_l2_denominator": float(primal_scale),
        "dual_residual_l2_numerator": float(np.linalg.norm(stationarity)),
        "dual_residual_l2_denominator": float(dual_scale),
        "primal_equation_max_abs": float(np.abs(equation).max(initial=0)),
        "stationarity_max_abs": float(np.abs(stationarity).max(initial=0)),
        "primal_objective": primal,
        "dual_objective": dual_objective,
        "gap_abs": gap,
        "gap_rel": relative_gap,
        "actual_guarded_cone_violation": float(absolute_violation.max(initial=0)),
        "normalized_actual_cone_violation": normalized_cone,
        "solver_slack_cone_violation": float(slack_violation.max(initial=0)),
        "normalized_solver_slack_cone_violation": normalized_slack,
        "dual_cone_violation": float(dual_violation.max(initial=0)),
        "normalized_dual_cone_violation": normalized_dual,
        "complementarity_sum": float(complementarity.sum()),
        "complementarity_max_abs": float(np.abs(complementarity).max(initial=0)),
        "full_cones": len(layout.dimensions),
        "full_rows": len(rhs),
        "tolerances": {
            "feasibility": settings.tol_feas,
            "gap_abs": settings.tol_gap_abs,
            "gap_rel": settings.tol_gap_rel,
        },
    }


def solve(energy, linear, matrix, rhs, cones, settings, maximum_rounds=32):
    began = time.monotonic()
    matrix = matrix.tocsr()
    layout = ConeLayout([cone.dim for cone in cones])
    assert layout.starts[-1] == len(rhs)
    unconstrained = spsolve(energy, -linear)
    if not np.isfinite(unconstrained).all():
        raise ValueError("Nonfinite unconstrained minimum")
    active = layout.violations(rhs - matrix @ unconstrained) > 0
    trace = []
    last = None
    accepted = False
    reason = "separation_limit"
    for iteration in range(maximum_rounds):
        selected = np.flatnonzero(active)
        selected_rows = layout.selected_rows(selected)
        reduced = matrix[selected_rows].tocsc()
        solver = clarabel.DefaultSolver(
            sparse.triu(energy, format="csc"),
            linear,
            reduced,
            rhs[selected_rows],
            [cones[k] for k in selected],
            settings,
        )
        result = solver.solve()
        x = np.asarray(result.x)
        actual_slack = rhs - matrix @ x
        full_slack = actual_slack.copy()
        full_slack[selected_rows] = result.s
        full_dual = np.zeros(len(rhs))
        full_dual[selected_rows] = result.z
        full = certificate(
            energy, linear, matrix, rhs, layout, x, full_slack, full_dual, settings
        )
        violations = layout.violations(actual_slack)
        newly_violated = np.flatnonzero((violations > 0) & ~active)
        record = {
            "round": iteration,
            "status": str(result.status),
            "selected_cones": selected.tolist(),
            "selected_rows": len(selected_rows),
            "new_violations": newly_violated.tolist(),
            "iterations": result.iterations,
            "solve_time_s": result.solve_time,
            "reduced_primal_residual": result.r_prim,
            "reduced_dual_residual": result.r_dual,
            "reduced_primal_objective": result.obj_val,
            "reduced_dual_objective": result.obj_val_dual,
            "full_certificate": full,
        }
        trace.append(record)
        last = SimpleNamespace(
            status=result.status,
            x=x,
            s=full_slack,
            z=full_dual,
            iterations=sum(item["iterations"] for item in trace),
            solve_time=sum(item["solve_time_s"] for item in trace),
            r_prim=full["primal_residual"],
            r_dual=full["dual_residual"],
            obj_val=full["primal_objective"],
            obj_val_dual=full["dual_objective"],
        )
        if str(result.status) != "Solved":
            reason = "unresolved_reduced_status"
            break
        if len(newly_violated):
            active[newly_violated] = True
            continue
        accepted = full["pass"]
        reason = "full_certificate_pass" if accepted else "full_certificate_failed"
        break
    if last is None:
        raise ValueError("At least one bounded working-set round is required")
    last.working_set = {
        "accepted": accepted,
        "reason": reason,
        "rounds": trace,
        "maximum_rounds": maximum_rounds,
        "elapsed_s": time.monotonic() - began,
        "initial_unconstrained_norm": float(np.linalg.norm(unconstrained)),
    }
    return last
