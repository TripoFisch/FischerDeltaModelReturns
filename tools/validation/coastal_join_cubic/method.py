"""Hard convex sufficient Bernstein bounds for one raw-ocean P3 replacement."""
from __future__ import annotations

import time

import clarabel
import numpy as np
from scipy import sparse

from tools.validation.coastal_join_constraints.raw_method import RawConstrained

from .model import CONVERT, SAMPLES, derivatives


def local_operator(model, values):
    """Local (cell,sample,dof,component) coefficients -> sparse global map."""
    nt, ns, nd, nc = values.shape
    rows = np.repeat(np.arange(nt*ns*nc), nd)
    cols = np.broadcast_to(model.dofs[:, None, None, :], (nt, ns, nc, nd)).ravel()
    return sparse.coo_matrix((values.transpose(0, 1, 3, 2).ravel(), (rows, cols)), shape=(nt*ns*nc, model.dof_n)).tocsr()


def bound_operators(inputs, fields):
    """Return normalized vector Bernstein maps, each valid on full support."""
    m = inputs.model
    h, u = fields[:2]
    hv, uv = h[m.tri], u[m.tri]
    hs = hv@SAMPLES.T
    us = np.einsum('tiv,pi->tpv', uv, SAMPLES)
    if np.min(hv) < .1 or not np.isfinite(hv).all() or not np.isfinite(uv).all():
        raise ValueError('Finite wet H and velocity required')
    gradient, hessian = derivatives(m.gradient[:, None], SAMPLES[None])
    q = np.stack([gradient[..., 1], -gradient[..., 0]], axis=-1)
    dq = np.stack([hessian[..., 1, :], -hessian[..., 0, :]], axis=-2)
    dh = np.einsum('ti,tij->tj', hv, m.gradient)
    du = np.einsum('tiv,tij->tvj', uv, m.gradient)
    velocity_matrix = np.einsum('pq,tqiv->tpiv', CONVERT, q)
    velocity_offset = np.einsum('pq,tqv->tpv', CONVERT, us*hs[..., None])
    depth = hs@CONVERT.T
    gradient_matrix = np.einsum('pq,tqivw->tpivw', CONVERT,
        dq*hs[..., None, None, None]-q[..., None]*dh[:, None, None, None, :])
    gradient_offset = np.einsum('pq,tqvw->tpvw', CONVERT, du[:, None]*hs[..., None, None]**2)
    depth_squared = hs**2@CONVERT.T
    velocity_matrix /= depth[..., None, None]
    velocity_offset /= depth[..., None]
    gradient_matrix /= depth_squared[..., None, None, None]
    gradient_offset /= depth_squared[..., None, None]
    speed = local_operator(m, velocity_matrix), velocity_offset.reshape(-1, 2)
    grad = local_operator(m, gradient_matrix.reshape(len(m.tri), 6, 10, 4)), gradient_offset.reshape(-1, 4)
    # Edge quadratic numerator, with positive elevated H denominator.
    edge = m.interior
    owners = inputs.edge_owner[edge]
    aa, bb = inputs.edge_local[edge].T
    oa, ob = inputs.other_local.T
    bary = np.stack([np.eye(3)[aa], .5*(np.eye(3)[aa]+np.eye(3)[bb]), np.eye(3)[bb]], axis=1)
    other = np.stack([np.eye(3)[oa], .5*(np.eye(3)[oa]+np.eye(3)[ob]), np.eye(3)[ob]], axis=1)
    tangent = m.xy[m.edges[edge, 1]]-m.xy[m.edges[edge, 0]]
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    convert_edge = np.array([[1., 0., 0.], [-.5, 2., -.5], [0., 0., 1.]])
    ops = []
    for cells, weights in ((owners, bary), (inputs.other_owner, other)):
        g, _ = derivatives(m.gradient[cells, None], weights)
        rotated = np.stack([g[..., 1], -g[..., 0]], axis=-1)
        scalar = np.einsum('epiv,ev->epi', rotated, tangent)
        scalar = np.einsum('pq,eqi->epi', convert_edge, scalar)
        hh = np.c_[h[m.edges[edge, 0]], h[m.edges[edge]].mean(axis=1), h[m.edges[edge, 1]]]
        scalar /= hh[..., None]
        rows = np.repeat(np.arange(len(edge)*3), 10)
        cols = np.broadcast_to(m.dofs[cells, None], scalar.shape).ravel()
        ops.append(sparse.coo_matrix((scalar.ravel(), (rows, cols)), shape=(len(edge)*3, m.dof_n)).tocsr())
    return [speed, grad, (ops[0]-ops[1], np.zeros((len(edge)*3, 1)))]


class Constrained(RawConstrained):
    def solve(self, states, objective_lift, save_failure=None):
        began = time.monotonic()
        data, maxima = [], []
        for fields, lift, factor in states:
            operators, limits = bound_operators(self.inputs, fields), self.limits(fields, self.model)
            fractions = []
            for kind, (operator, offset) in enumerate(operators):
                vector = (operator@lift).reshape(offset.shape)+offset
                fractions.append(float(np.linalg.norm(vector, axis=1).max(initial=0)/limits[kind]))
            maxima.append(fractions)
            data.append((operators, limits, lift, factor))
        if all(max(x) <= 1-self.margin/2 for x in maxima):
            return np.zeros(self.count), {'success': True, 'status': 'unconstrained_admissible',
                'bernstein_bound_fractions': maxima, 'elapsed_s': time.monotonic()-began, 'iterations': []}
        matrices, rhs, cones = [], [], []
        for operators, limits, lift, factor in data:
            for kind, (operator, offset) in enumerate(operators):
                dim = offset.shape[1]
                vector = (offset.ravel()+operator@lift)/limits[kind]
                linear = (factor*(operator@self.free)/limits[kind]).tocoo()
                rows = linear.row+linear.row//dim+1
                count = len(vector)//dim
                matrices.append(sparse.coo_matrix((-linear.data, (rows, linear.col)), shape=(count*(dim+1), self.count)).tocsc())
                rhs.append(np.c_[np.full(count, 1-self.margin), vector.reshape(count, dim)].ravel())
                cones.extend([clarabel.SecondOrderConeT(dim+1) for _ in range(count)])
        matrix, b = sparse.vstack(matrices, format='csc'), np.concatenate(rhs)
        linear_energy = np.asarray(self.free.T@(self.model.stiffness@objective_lift)).ravel()
        scale, lift_energy = 1., None
        if self.plan.get('numerical_repair'):
            lift_energy = self.model.correction_energy(objective_lift)
            scale = np.sqrt(lift_energy) if lift_energy > 0 else 1.
            if not np.isfinite(scale) or scale <= 0:
                raise ValueError('Invalid energy scale')
            # x=scale*y, divide the entire quadratic objective by scale^2.
            # This leaves P unchanged, A -> scale*A, q -> q/scale, b unchanged.
            matrix = matrix*scale
            linear_energy = linear_energy/scale
        settings = clarabel.DefaultSettings()
        settings.verbose, settings.max_threads = False, 1
        settings.max_iter = self.plan['solver']['maximum_iterations']
        settings.time_limit = self.plan['solver']['per_solve_seconds']
        for key in ('tol_gap_abs', 'tol_gap_rel', 'tol_feas'):
            setattr(settings, key, self.plan['solver'][key])
        if self.plan.get('numerical_refinement'):
            settings.iterative_refinement_abstol = 64*np.finfo(float).eps
            settings.iterative_refinement_reltol = 64*np.finfo(float).eps
            settings.iterative_refinement_max_iter = 30
            settings.iterative_refinement_stop_ratio = 1.1
        if self.plan.get('constraint_generation'):
            if self.plan.get('canonical_tangents'):
                from .numerical_repair.canonical import solve_canonical
                result = solve_canonical(self.energy, linear_energy, matrix, b, cones, settings,
                    self, states, scale, maximum_rounds=self.plan['constraint_generation']['maximum_rounds'])
            else:
                from .numerical_repair.working_set import solve
                result = solve(self.energy, linear_energy, matrix, b, cones, settings,
                    maximum_rounds=self.plan['constraint_generation']['maximum_rounds'])
        else:
            solver = clarabel.DefaultSolver(sparse.triu(self.energy, format='csc'), linear_energy, matrix, b, cones, settings)
            result = solver.solve()
        receipt = {'status': str(result.status), 'iterations': result.iterations, 'solve_time_s': result.solve_time,
            'primal_residual': result.r_prim, 'dual_residual': result.r_dual, 'objective': result.obj_val,
            'dual_objective': result.obj_val_dual, 'variables': self.count, 'rows': len(b), 'cones': len(cones),
            'coordinate_scale': float(scale), 'unconstrained_lift_energy': lift_energy,
            'unscaled_objective': result.obj_val*scale**2, 'unscaled_dual_objective': result.obj_val_dual*scale**2}
        returned = scale*np.asarray(result.x)
        success = str(result.status) == 'Solved'
        if self.plan.get('constraint_generation'):
            receipt['constraint_generation'] = result.working_set
            success = success and result.working_set['accepted']
        after = []
        if success:
            for operators, limits, lift, factor in data:
                psi = lift+factor*(self.free@returned)
                after.append([float(np.linalg.norm((op@psi).reshape(offset.shape)+offset, axis=1).max(initial=0)/limits[k])
                              for k, (op, offset) in enumerate(operators)])
            success = all(max(x) <= 1 for x in after)
        if not success and save_failure:
            save_failure(matrix, b, self.energy, linear_energy, cones, result)
        return returned, {'success': success, 'status': str(result.status) if not success else 'solved',
            'iterations': [receipt], 'bernstein_bound_fractions_before_solve': maxima,
            'bernstein_bound_fractions': after, 'elapsed_s': time.monotonic()-began}
