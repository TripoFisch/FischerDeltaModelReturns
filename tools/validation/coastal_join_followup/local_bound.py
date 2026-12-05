"""Independent local P2 transport feasibility bounds; never constructs a carrier."""
from __future__ import annotations

import numpy as np


def gradients(xy):
    """Nodal affine basis gradients from an independent 3x3 solve."""
    xy = np.asarray(xy, float)
    inverse = np.linalg.inv(np.c_[np.ones(3), xy-xy[:1]])
    return inverse[1:].T


def constraint_family(xy, edge_constraints):
    """Return q0 + null*t for div(q)=0 and supplied edge moment constraints.

    Each edge entry is (local a, local b, outward normal times edge length,
    integral q.n ds in normalized s, centered first moment). q is linear.
    """
    gradient = gradients(xy)
    rows, values = [gradient.reshape(-1)], [0.0]
    for a, b, normal, zeroth, first in edge_constraints:
        for node, target in ((a, zeroth - 3*first), (b, zeroth + 3*first)):
            row = np.zeros((3, 2))
            row[node] = normal
            rows.append(row.ravel())
            values.append(target)
    matrix, rhs = np.asarray(rows), np.asarray(values)
    scale = np.linalg.norm(matrix, axis=1)
    matrix, rhs = matrix/scale[:, None], rhs/scale
    left, singular, right = np.linalg.svd(matrix, full_matrices=True)
    rank = int(np.sum(singular > 1e-12*singular[0]))
    particular = right[:rank].T @ ((left[:, :rank].T @ rhs) / singular[:rank])
    residual = np.max(np.abs(matrix@particular-rhs))
    if residual > 1e-9 * max(1., np.max(np.abs(rhs))):
        raise ValueError('Incompatible local transport constraints')
    return particular.reshape(3, 2), right[rank:].reshape(-1, 3, 2), {
        'rank': rank, 'nullity': 6-rank, 'scaled_constraint_residual': float(residual),
        'nonzero_condition_number': float(singular[0]/singular[rank-1])}


def velocity_gradients(xy, depth, base, transport):
    """Exact gradients of base(x)+q(x)/H(x), at all three vertices."""
    gradient = gradients(xy)
    h, u, q = np.asarray(depth), np.asarray(base), np.asarray(transport)
    dh, du, dq = h@gradient, u.T@gradient, q.T@gradient
    return du[None] + dq[None]/h[:, None, None] - q[:, :, None]*dh[None, None, :]/h[:, None, None]**2


def minimax_quadratics(offset, direction):
    """Globally minimize max_i ||offset_i+t direction_i||² in one variable.

    All minima occur at a stationary point of an active quadratic or a crossing
    of active quadratics. Returned active slopes give a convex optimality check.
    Floating arithmetic is used; no interval-certified bound is claimed.
    """
    a, b = np.asarray(offset).reshape(len(offset), -1), np.asarray(direction).reshape(len(direction), -1)
    aa, bb, cc = np.sum(b*b, axis=1), 2*np.sum(a*b, axis=1), np.sum(a*a, axis=1)
    candidates = [0.]
    for curvature, slope in zip(aa, bb):
        if curvature > 0:
            candidates.append(-slope/(2*curvature))
    for i in range(len(aa)):
        for j in range(i):
            polynomial = np.array([aa[i]-aa[j], bb[i]-bb[j], cc[i]-cc[j]])
            nonzero = np.flatnonzero(polynomial != 0)
            if not len(nonzero):
                continue
            for root in np.roots(polynomial[nonzero[0]:]):
                if abs(root.imag) <= 1e-9*max(1., abs(root.real)):
                    candidates.append(float(root.real))
    def objective(t):
        return float(np.max(np.sum((a+t*b)**2, axis=1)))
    chosen = min(candidates, key=objective)
    values = np.sum((a+chosen*b)**2, axis=1)
    largest = float(values.max())
    active = np.flatnonzero(np.abs(values-largest) <= 1e-10*max(largest, 1e-20))
    slopes = 2*aa[active]*chosen+bb[active]
    tolerance = 1e-10*max(float(np.max(2*np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1))),
                         float(np.max(2*aa*abs(chosen))), 1e-20)
    if slopes.min() > tolerance or slopes.max() < -tolerance:
        raise ValueError('Local minimax failed active-subgradient certificate')
    return chosen, {'maximum_gradient': float(np.sqrt(largest)), 'parameter': float(chosen),
        'candidate_count': len(candidates), 'active_vertices': active.tolist(),
        'active_slopes': slopes.tolist(), 'subgradient_tolerance': tolerance,
        'active_subgradient_contains_zero': True}


def local_minimum(xy, depth, base, edges):
    particular, null, info = constraint_family(xy, edges)
    info.update(particular_transport=particular.tolist(), null_directions=null.tolist())
    before = velocity_gradients(xy, depth, base, particular)
    if len(null) > 1:
        return None, {**info, 'solved': False, 'reason': 'more than one local degree of freedom'}
    if len(null) == 0:
        return particular, {**info, 'solved': True, 'maximum_gradient': float(np.linalg.norm(before, axis=(1, 2)).max()),
                            'parameter': None, 'active_subgradient_contains_zero': True}
    direction = velocity_gradients(xy, depth, np.zeros_like(base), null[0])
    parameter, certificate = minimax_quadratics(before, direction)
    return particular + parameter*null[0], {**info, **certificate, 'solved': True}
