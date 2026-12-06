"""Exact intersection of analytically parallel tangent slabs across time.

No near-duplicate search is used. The common numerator is derived directly
from geometry. Original SOC rows and a mapped full dual remain the final
certificate, so reduced-row normalization cannot admit the candidate.
"""

from __future__ import annotations

import hashlib

import clarabel
import numpy as np
from scipy import sparse

from tools.validation.coastal_join_cubic.model import derivatives

from .working_set import ConeLayout, certificate, solve


def tangent_numerator(inputs):
    m = inputs.model
    edge = m.interior
    owners = inputs.edge_owner[edge]
    aa, bb = inputs.edge_local[edge].T
    oa, ob = inputs.other_local.T
    bary = np.stack(
        [np.eye(3)[aa], 0.5 * (np.eye(3)[aa] + np.eye(3)[bb]), np.eye(3)[bb]], axis=1
    )
    other = np.stack(
        [np.eye(3)[oa], 0.5 * (np.eye(3)[oa] + np.eye(3)[ob]), np.eye(3)[ob]], axis=1
    )
    tangent = m.xy[m.edges[edge, 1]] - m.xy[m.edges[edge, 0]]
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    convert = np.array([[1.0, 0.0, 0.0], [-0.5, 2.0, -0.5], [0.0, 0.0, 1.0]])
    operators = []
    for cells, weights in ((owners, bary), (inputs.other_owner, other)):
        gradient, _ = derivatives(m.gradient[cells, None], weights)
        rotated = np.stack([gradient[..., 1], -gradient[..., 0]], axis=-1)
        scalar = np.einsum("epiv,ev->epi", rotated, tangent)
        scalar = np.einsum("pq,eqi->epi", convert, scalar)
        rows = np.repeat(np.arange(len(edge) * 3), 10)
        columns = np.broadcast_to(m.dofs[cells, None], scalar.shape).ravel()
        operators.append(
            sparse.coo_matrix(
                (scalar.ravel(), (rows, columns)), shape=(len(edge) * 3, m.dof_n)
            ).tocsr()
        )
    return operators[0] - operators[1]


def metadata(controller, states, scale):
    m = controller.model
    common = (tangent_numerator(controller.inputs) @ controller.free * scale).tocsr()
    weights = []
    for fields, _, factor in states:
        if factor <= 0:
            raise ValueError(
                "Positive temporal factor required for analytic slab intersection"
            )
        h = fields[0]
        hh = np.c_[
            h[m.edges[m.interior, 0]],
            h[m.edges[m.interior]].mean(axis=1),
            h[m.edges[m.interior, 1]],
        ]
        weights.append((controller.limits(fields, m)[2] * hh / factor).ravel())
    return common, np.array(weights), 6 * len(m.tri)


def transform(matrix, rhs, dimensions, common, weights, cell_coefficients):
    """Return exact scalar intersections and original-row/dual reconstruction map."""
    dimensions = np.asarray(dimensions)
    weights = np.asarray(weights)
    ntime, ntangent = weights.shape
    if not np.isfinite(weights).all() or np.any(weights <= 0):
        raise ValueError("Finite positive slab weights required")
    expected = np.tile(
        np.r_[
            np.full(cell_coefficients, 3),
            np.full(cell_coefficients, 5),
            np.full(ntangent, 2),
        ],
        ntime,
    )
    if not np.array_equal(dimensions, expected):
        raise ValueError("Original cone family/order contract changed")
    layout = ConeLayout(dimensions)
    per_time = 2 * cell_coefficients + ntangent
    tangent_ids = (
        np.arange(ntime)[:, None] * per_time
        + 2 * cell_coefficients
        + np.arange(ntangent)[None]
    )
    scalar_rows, vector_rows = (
        layout.starts[tangent_ids],
        layout.starts[tangent_ids] + 1,
    )
    matrix = matrix.tocsr()
    if np.any(matrix[scalar_rows.ravel()].data != 0):
        raise ValueError("Original tangent scalar bound unexpectedly variable")
    common = common.tocsr()
    scale = max(1.0, float(np.abs(common.data).max(initial=0)))
    errors = []
    for j in range(ntime):
        difference = sparse.diags(weights[j]) @ matrix[vector_rows[j]] + common
        errors.append(float(np.abs(difference.data).max(initial=0)))
    if max(errors) > 128 * np.finfo(float).eps * scale:
        raise ValueError(
            "Analytic common tangent identity exceeds predeclared roundoff bound"
        )
    upper = weights * (rhs[scalar_rows] - rhs[vector_rows])
    negative_lower = weights * (rhs[scalar_rows] + rhs[vector_rows])
    up_arg, low_arg = np.argmin(upper, axis=0), np.argmin(negative_lower, axis=0)
    positions = np.arange(ntangent)
    retained_cones = np.flatnonzero(dimensions != 2)
    retained_rows = layout.selected_rows(retained_cones)
    reduced_matrix = sparse.vstack(
        [matrix[retained_rows], common, -common], format="csc"
    )
    reduced_rhs = np.r_[
        rhs[retained_rows], upper[up_arg, positions], negative_lower[low_arg, positions]
    ]
    cones = [clarabel.SecondOrderConeT(int(dimensions[k])) for k in retained_cones]
    cones += [clarabel.NonnegativeConeT(1) for _ in range(2 * ntangent)]
    mapping = {
        "retained_rows": retained_rows,
        "scalar_rows": scalar_rows,
        "vector_rows": vector_rows,
        "upper_argmin": up_arg,
        "lower_argmin": low_arg,
        "weights": weights,
        "original_layout": layout,
        "retained_row_count": len(retained_rows),
        "identity_max_abs_errors": errors,
        "identity_roundoff_bound": 128 * np.finfo(float).eps * scale,
    }
    return reduced_matrix, reduced_rhs, cones, mapping


def map_original(matrix, rhs, x, canonical_slack, canonical_dual, mapping):
    actual = rhs - matrix @ x
    slack, dual = actual.copy(), np.zeros(len(rhs))
    retained = mapping["retained_rows"]
    slack[retained] = canonical_slack[: len(retained)]
    dual[retained] = canonical_dual[: len(retained)]
    rows0, rows1 = mapping["scalar_rows"], mapping["vector_rows"]
    plus, minus = actual[rows0] + actual[rows1], actual[rows0] - actual[rows1]
    ntangent = rows0.shape[1]
    position = np.arange(ntangent)
    for side, selector in enumerate((mapping["upper_argmin"], mapping["lower_argmin"])):
        start = len(retained) + side * ntangent
        values = canonical_dual[start : start + ntangent]
        weights = mapping["weights"][selector, position]
        r0, r1 = rows0[selector, position], rows1[selector, position]
        np.add.at(dual, r0, weights * values)
        np.add.at(dual, r1, (-1 if side == 0 else 1) * weights * values)
        (minus if side == 0 else plus)[selector, position] = (
            canonical_slack[start : start + ntangent] / weights
        )
    slack[rows0] = 0.5 * (plus + minus)
    slack[rows1] = 0.5 * (plus - minus)
    return slack, dual


def solve_canonical(
    energy,
    linear,
    matrix,
    rhs,
    cones,
    settings,
    controller,
    states,
    scale,
    maximum_rounds=32,
):
    common, weights, count = metadata(controller, states, scale)
    new_matrix, new_rhs, new_cones, mapping = transform(
        matrix, rhs, [c.dim for c in cones], common, weights, count
    )
    result = solve(
        energy, linear, new_matrix, new_rhs, new_cones, settings, maximum_rounds
    )
    slack, dual = map_original(matrix, rhs, result.x, result.s, result.z, mapping)
    full = certificate(
        energy,
        linear,
        matrix,
        rhs,
        mapping["original_layout"],
        result.x,
        slack,
        dual,
        settings,
    )
    result.working_set["canonical_full_certificate"] = result.working_set["rounds"][-1][
        "full_certificate"
    ]
    result.working_set["original_full_certificate"] = full
    result.working_set["parallel_slab_identity"] = {
        "maximum_absolute_errors": mapping["identity_max_abs_errors"],
        "roundoff_bound": mapping["identity_roundoff_bound"],
        "upper_argmin_sha256": hashlib.sha256(
            mapping["upper_argmin"].astype("<i8").tobytes()
        ).hexdigest(),
        "lower_argmin_sha256": hashlib.sha256(
            mapping["lower_argmin"].astype("<i8").tobytes()
        ).hexdigest(),
        "upper_argmin_time_counts": np.bincount(
            mapping["upper_argmin"], minlength=len(states)
        ).tolist(),
        "lower_argmin_time_counts": np.bincount(
            mapping["lower_argmin"], minlength=len(states)
        ).tolist(),
        "argmin_digest_encoding": "C-order little-endian int64; original geometry edge/coefficient order",
        "original_cones": len(cones),
        "canonical_cones": len(new_cones),
    }
    result.working_set["accepted"] = result.working_set["accepted"] and full["pass"]
    if not full["pass"]:
        result.working_set["reason"] = "original_full_certificate_failed"
    result.s, result.z = slack, dual
    result.r_prim, result.r_dual = full["primal_residual"], full["dual_residual"]
    result.obj_val, result.obj_val_dual = (
        full["primal_objective"],
        full["dual_objective"],
    )
    return result
