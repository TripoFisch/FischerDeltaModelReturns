"""One hard-constrained P2 carrier, using a convex cone solve and separation."""
from __future__ import annotations

import time

import clarabel
import numpy as np
from scipy import sparse

from tools.validation.coastal_flux_e4.extrema import (
    derivative_numerator,
    norm_square_polynomial,
    stationary_points,
)


def point_operator(model, depth, base, cells, bary, derivative=False):
    """Sparse affine map from global psi to actual velocity or its gradient."""
    cells, bary = np.asarray(cells, int), np.asarray(bary, float)
    nodes, g = model.tri[cells], model.gradient[cells]
    h = np.sum(depth[nodes] * bary, axis=1)
    if not np.isfinite(h).all() or np.min(h) < .1:
        raise ValueError("Actual finite wet H required")
    vertex = g * (4*bary[:, :, None]-1)
    edge = [4*(bary[:, a, None]*g[:, b]+bary[:, b, None]*g[:, a]) for a, b in ((0, 1), (1, 2), (2, 0))]
    grad = np.concatenate([vertex, np.stack(edge, axis=1)], axis=1)
    q = np.stack([grad[:, :, 1], -grad[:, :, 0]], axis=-1)
    if derivative:
        vertices = 4*g[:, :, :, None]*g[:, :, None, :]
        edges = [4*(g[:, a, :, None]*g[:, b, None, :]+g[:, b, :, None]*g[:, a, None, :]) for a, b in ((0, 1), (1, 2), (2, 0))]
        hessian = np.concatenate([vertices, np.stack(edges, axis=1)], axis=1)
        dq = np.stack([hessian[:, :, 1], -hessian[:, :, 0]], axis=-2)
        dh = np.einsum("ni,nij->nj", depth[nodes], g)
        values = (dq/h[:, None, None, None]-q[..., None]*dh[:, None, None, :]/h[:, None, None, None]**2).reshape(-1, 6, 4)
        offset = np.einsum("niv,nij->nvj", base[nodes], g).reshape(-1, 4)
    else:
        values = q/h[:, None, None]
        offset = np.sum(base[nodes]*bary[:, :, None], axis=1)
    components = values.shape[-1]
    rows = np.repeat(np.arange(len(cells)*components), 6)
    cols = np.broadcast_to(model.dofs[cells, None, :], (len(cells), components, 6)).ravel()
    matrix = sparse.coo_matrix((values.transpose(0, 2, 1).ravel(), (rows, cols)), shape=(len(cells)*components, model.dof_n)).tocsr()
    return matrix, offset


def extrema_locations(h, u, q, gradients):
    """Exact spatial separator: maxima and locations on each triangle boundary."""
    gu = np.einsum("tiv,tij->tvj", u, gradients)
    gq = np.einsum("tiv,tij->tvj", q, gradients)
    gh = np.einsum("ti,tij->tj", h, gradients)
    values = [np.zeros(len(h)), np.zeros(len(h))]
    locations = [np.tile([1., 0., 0.], (len(h), 1)) for _ in range(2)]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        h0, dh = h[:, a], h[:, b]-h[:, a]
        u0, du = u[:, a], u[:, b]-u[:, a]
        q0, dq = q[:, a], q[:, b]-q[:, a]
        speed_p = np.stack([u0*h0[:, None]+q0, u0*dh[:, None]+du*h0[:, None]+dq, du*dh[:, None]], axis=1)
        n0 = gq*h0[:, None, None]-q0[:, :, None]*gh[:, None, :]
        dn = gq*dh[:, None, None]-dq[:, :, None]*gh[:, None, :]
        gradient_p = np.stack([gu*h0[:, None, None]**2+n0, 2*gu*(h0*dh)[:, None, None]+dn, gu*dh[:, None, None]**2], axis=1).reshape(len(h), 3, 4)
        for kind, polynomial, power in ((0, speed_p, 2), (1, gradient_p, 4)):
            derivative = derivative_numerator(norm_square_polynomial(polynomial), h0, dh, power)
            s = stationary_points(derivative if kind == 0 else derivative[:, :4])
            hh = h0[:, None]+dh[:, None]*s
            if kind == 0:
                vector = u0[:, None]+du[:, None]*s[..., None]+(q0[:, None]+dq[:, None]*s[..., None])/hh[..., None]
                norms = np.linalg.norm(vector, axis=-1)
            else:
                vector = gu[:, None]+(n0[:, None]+dn[:, None]*s[:, :, None, None])/hh[:, :, None, None]**2
                norms = np.linalg.norm(vector, axis=(2, 3))
            chosen = np.argmax(norms, axis=1)
            candidate = norms[np.arange(len(h)), chosen]
            update = candidate > values[kind]
            at = s[np.arange(len(h)), chosen]
            locations[kind][update] = 0.
            locations[kind][update, a] = 1-at[update]
            locations[kind][update, b] = at[update]
            values[kind] = np.maximum(values[kind], candidate)
    return values, locations


class Constrained:
    def __init__(self, inputs, plan):
        self.inputs, self.model, self.plan = inputs, inputs.model, plan
        model = self.model
        p = model.prolongation
        energy = (p.T@model.stiffness@p).tocsc()
        scale = 1/np.sqrt(energy.diagonal())
        self.free = p@sparse.diags(scale)
        self.energy = (self.free.T@model.stiffness@self.free).tocsc()
        self.count = self.free.shape[1]
        self.margin = plan["numerical_margin_relative"]

    def tangent_operator(self, fields):
        m, i = self.model, self.inputs
        h, u = fields[:2]
        owners = i.edge_owner[m.interior]
        bary_a = np.eye(3)[i.edge_local[m.interior]].reshape(-1, 3)
        bary_b = np.eye(3)[i.other_local].reshape(-1, 3)
        a, _ = point_operator(m, h, u, np.repeat(owners, 2), bary_a)
        b, _ = point_operator(m, h, u, np.repeat(i.other_owner, 2), bary_b)
        tangent = m.xy[m.edges[m.interior, 1]]-m.xy[m.edges[m.interior, 0]]
        tangent /= np.linalg.norm(tangent, axis=1)[:, None]
        tangent = np.repeat(tangent, 2, axis=0)
        rows = np.repeat(np.arange(len(tangent)), 2)
        dot = sparse.coo_matrix((tangent.ravel(), (rows, np.arange(2*len(tangent)))), shape=(len(tangent), 2*len(tangent)))
        return (dot@(a-b)).tocsr()

    @staticmethod
    def limits(fields, model):
        u = fields[1]
        speed = float(np.linalg.norm(u, axis=1).max())
        gradient = float(np.linalg.norm(np.einsum("tiv,tij->tvj", u[model.tri], model.gradient), axis=(1, 2)).max())
        if speed <= 0 or gradient <= 0:
            raise ValueError("Original ratio gates require positive control speed and gradient")
        return np.array([2*speed, 2*gradient, speed])

    def solve(self, states, objective_lift, save_failure=None):
        """states=(fields, fixed psi lift, free scalar multiplier) at actual times.

        Endpoint objective is original E4 energy. At an interval the objective
        is that same energy at the midpoint; only its bubble's free DOFs move.
        """
        m = self.model
        began = time.monotonic()
        samples = []
        for fields, lift, factor in states:
            samples.append({"fields": fields, "lift": lift, "factor": factor, "limits": self.limits(fields, m),
                "cells": [np.repeat(np.arange(len(m.tri)), 3) for _ in range(2)],
                "bary": [np.tile(np.eye(3), (len(m.tri), 1)) for _ in range(2)],
                "tangent": self.tangent_operator(fields)})
        trace = []
        solution = np.zeros(self.count)
        for iteration in range(self.plan["solver"]["separation_iterations"]+1):
            violations, maxima = [], []
            for state in samples:
                fields, lift, factor = state["fields"], state["lift"], state["factor"]
                psi = lift+factor*(self.free@solution)
                q = m.transport_vertices(psi)
                values, locations = extrema_locations(fields[0][m.tri], fields[1][m.tri], q, m.gradient)
                tangent = float(np.max(np.abs(state["tangent"]@psi), initial=0.))
                ratios = np.r_[values[0].max(), values[1].max(), tangent]/state["limits"]
                maxima.append(ratios.tolist())
                for kind in range(2):
                    bad = np.flatnonzero(values[kind] > state["limits"][kind]*(1-self.margin/2))
                    violations.append((state, kind, bad, locations[kind][bad]))
            if all(max(row) <= 1-self.margin/2 for row in maxima):
                return solution, {"success": True, "status": "unconstrained_admissible" if not trace else "solved", "iterations": trace,
                    "continuous_bound_fractions": maxima, "elapsed_s": time.monotonic()-began}
            if iteration == self.plan["solver"]["separation_iterations"]:
                return solution, {"success": False, "status": "separation_limit", "iterations": trace, "continuous_bound_fractions": maxima}
            if iteration:
                for state, kind, bad, bary in violations:
                    state["cells"][kind] = np.r_[state["cells"][kind], bad]
                    state["bary"][kind] = np.r_[state["bary"][kind], bary]
            matrices, rhs, cones = [], [], []
            for state in samples:
                fields, lift, factor = state["fields"], state["lift"], state["factor"]
                for kind in range(3):
                    if kind < 2:
                        operator, offset = point_operator(m, *fields[:2], state["cells"][kind], state["bary"][kind], derivative=bool(kind))
                    else:
                        operator = state["tangent"]
                        offset = np.zeros((operator.shape[0], 1))
                    dim = offset.shape[1]
                    offset = (offset.ravel()+operator@lift)/state["limits"][kind]
                    linear = (factor*(operator@self.free)/state["limits"][kind]).tocoo()
                    rows = linear.row+linear.row//dim+1
                    count = len(offset)//dim
                    matrices.append(sparse.coo_matrix((-linear.data, (rows, linear.col)), shape=(count*(dim+1), self.count)).tocsc())
                    rhs.append(np.c_[np.full(count, 1-self.margin), offset.reshape(count, dim)].ravel())
                    cones.extend([clarabel.SecondOrderConeT(dim+1) for _ in range(count)])
            matrix, b = sparse.vstack(matrices, format="csc"), np.concatenate(rhs)
            linear_energy = np.asarray(self.free.T@(m.stiffness@objective_lift)).ravel()
            settings = clarabel.DefaultSettings()
            settings.verbose = False
            settings.max_iter = self.plan["solver"]["maximum_iterations"]
            settings.max_threads = 1
            settings.time_limit = self.plan["solver"]["per_solve_seconds"]
            for key in ("tol_gap_abs", "tol_gap_rel", "tol_feas"):
                setattr(settings, key, self.plan["solver"][key])
            solver = clarabel.DefaultSolver(sparse.triu(self.energy, format="csc"), linear_energy, matrix, b, cones, settings)
            result = solver.solve()
            record = {"iteration": iteration, "status": str(result.status), "iterations": result.iterations,
                "solve_time_s": result.solve_time, "primal_residual": result.r_prim, "dual_residual": result.r_dual,
                "objective": result.obj_val, "dual_objective": result.obj_val_dual,
                "variables": self.count, "rows": len(b), "cones": len(cones)}
            trace.append(record)
            if str(result.status) != "Solved":
                if save_failure:
                    save_failure(matrix, b, self.energy, linear_energy, cones, result)
                return np.asarray(result.x), {"success": False, "status": str(result.status), "iterations": trace,
                    "continuous_bound_fractions_before_solve": maxima, "elapsed_s": time.monotonic()-began}
            solution = np.asarray(result.x)
        raise AssertionError("Unreachable bounded separator")
