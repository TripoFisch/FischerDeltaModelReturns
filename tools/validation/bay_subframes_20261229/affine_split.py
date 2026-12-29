"""Affine-invariant evaluation of the shared-gradient split cubic."""

import numpy as np

from smooth_graph import METHODS, SIDES, dot, field, maximum, polynomial, rotate, shapes

REF = np.array([[-1.0, -1.0], [2.0, -1.0], [-1.0, 2.0]]) / 3.0


def push(transform, value):
    return np.einsum("kji,ki...->kj...", transform, value)


def inverse(v):
    jac = (v[:, 1:] - v[:, :1]).transpose(0, 2, 1)
    det = jac[:, 0, 0] * jac[:, 1, 1] - jac[:, 1, 0] * jac[:, 0, 1]
    up = jac / det[:, None, None]
    # Analytic adjugate. Avoid multiplying the inverse by a nearly zero
    # determinant when mapping a very narrow element onto the reference.
    adj = -jac.copy()
    adj[:, 0, 0] = jac[:, 1, 1]
    adj[:, 1, 1] = jac[:, 0, 0]
    return up, adj, np.linalg.inv(jac)


def shape_multiplier(v, u, nodes, mid):
    up, adj, inv = inverse(v)
    reference = np.broadcast_to(REF, v.shape)
    coeff = push(adj, u)
    g = np.stack([push(adj, x) for x in nodes.transpose(1, 0, 2, 3, 4)], axis=1)
    # A transformed normal derivative generally mixes tangential and normal
    # physical derivatives. Specify both physical components first.
    trace = []
    for j, (l, r) in enumerate(SIDES):
        n = rotate(v[:, r] - v[:, l])
        n /= np.linalg.norm(n, axis=1)[:, None]
        normal = (
            6.0 * dot(n, u)[:, None, :] - dot(n, nodes[:, l] + nodes[:, r])
        ) * 0.25
        complete = (
            mid[:, j]
            + n[:, :, None, None] * (normal - dot(n, mid[:, j]))[:, None, :, :]
        )
        trace.append(push(adj, complete))
    transformed = np.stack(trace, axis=1)
    a, err = polynomial(reference, coeff, g, transformed)
    return a, up, inv, err


def audit_geometry(d):
    d.xy[d.tri]
    width = d.width
    den = np.zeros(3 * d.size)
    den[d.first] = width
    den[d.second[d.internal]] = width[d.internal]
    w = den.reshape(d.size, 3).max(axis=1)
    aspect = w * w / d.double
    return aspect


def describe(d, index):
    aspect = audit_geometry(d)
    return {
        "original_triangle": int(d.orig[index]),
        "aspect": float(aspect[index]),
        "depth_m": float(d.hcell[index]),
        "area_m2": float(d.double[index] / 2),
        "mesh_xy_m": d.centre[index].tolist(),
        "adjacent_opening": bool(np.isin(index, d.incident)),
    }


def check():
    tests = []
    for angle in (0.0, 0.47):
        matrix = np.array(
            [[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]]
        )
        for scale in (1.0, 100.0, 10000.0):
            xyz = np.array(
                [[0.0, 0.0], [1.0, 0.0], [0.35, 1.0 / scale]]
            ) @ matrix + np.array([1000.0, -11.0])
            v = (xyz - xyz.mean(0))[None, :, :]
            # A uniform transport must be returned identically.
            u = np.array([[[1.0, 0.3], [-0.2, 0.4]]])
            nodes = np.repeat(u[:, None, :, None, :], 3, axis=1)
            a, up, _inv, err = shape_multiplier(v, u, nodes, nodes)
            p = push(up, rotate(a[:, 0, 1:3]))[:, :, 0, :]
            tests.append(
                {
                    "angle": angle,
                    "aspect": scale,
                    "difference": float(abs(p - u).max()),
                    "residual": err,
                }
            )
    assert max(v["difference"] for v in tests) < 1.0e-7
    return tests


def compute(d, u, native=False):
    vertex, midpoint, ids = shapes(d, u)
    output = np.zeros((d.size, 2, len(METHODS), u.shape[-1]))
    diagnostics = {
        k: np.zeros(len(METHODS))
        for k in ("shared_trace", "flux", "bank", "divergence", "spoke")
    }
    matrix_residual = 0.0
    is_bank = np.zeros(len(d.first), bool)
    is_bank[d.shore] = True
    peak = (-1, -1)
    raw = (0.0, 0)
    for begin in range(0, d.size, 96):
        sub = slice(begin, begin + 96)
        tri = d.tri[sub]
        pos = d.xy[tri]
        span = np.max(d.width[ids[sub]], axis=1)
        v = (pos - pos.mean(axis=1)[:, None, :]) / span[:, None, None]
        corners, controls = vertex[tri], midpoint[ids[sub]]
        a, up, inv, err = shape_multiplier(v, u[sub], corners, controls)
        matrix_residual = max(matrix_residual, err)
        output[sub] = push(up, rotate(a[:, 0, 1:3]))
        if native:
            legacy, _ = polynomial(v, u[sub], corners, controls)
            gap = np.max(abs(output[sub] - rotate(legacy[:, 0, 1:3])), axis=(1, 2, 3))
            if gap.max() > raw[0]:
                raw = (float(gap.max()), begin + int(np.argmax(gap)))

        def evaluate(j, x, coeff=a, transform=up):
            return push(transform, field(coeff[:, j], x))

        for j, (l, r) in enumerate(SIDES):
            fa, fb = corners[:, l], corners[:, r]
            ii = ids[sub, j]
            n = d.normal[ii] / d.width[ii, None]
            normal = (6.0 * dot(n, u[sub])[:, None, :] - dot(n, fa + fb)) * 0.25
            fm = (
                controls[:, j]
                + n[:, :, None, None] * (normal - dot(n, controls[:, j]))[:, None, :, :]
            )
            trace = []
            for fraction in (0.0, 0.217, 0.5, 0.783, 1.0):
                x = np.broadcast_to(
                    REF[l] * (1.0 - fraction) + REF[r] * fraction, (len(v), 2)
                )
                value = evaluate(j, x)
                expected = (
                    fa * (1 - fraction) * (1 - 2 * fraction)
                    + fb * fraction * (2 * fraction - 1)
                    + fm * 4 * fraction * (1 - fraction)
                )
                diagnostics["shared_trace"] = np.maximum(
                    diagnostics["shared_trace"], maximum(value - expected)
                )
                normal_velocity = dot(n, value)
                diagnostics["bank"] = np.maximum(
                    diagnostics["bank"],
                    maximum(np.where(is_bank[ii, None, None], normal_velocity, 0.0)),
                )
                trace.append(normal_velocity)
            moment = (trace[0] + 4.0 * trace[2] + trace[4]) / 6.0
            error = (moment - dot(n, u[sub])[:, None, :]) * d.width[ii, None, None]
            per_cell = np.max(abs(error), axis=(1, 2))
            if per_cell.max() > peak[0]:
                peak = (float(per_cell.max()), begin + int(np.argmax(per_cell)))
            diagnostics["flux"] = np.maximum(diagnostics["flux"], maximum(error))
            for alpha in (0.0, 0.238, 0.5, 0.91, 1.0):
                point = np.broadcast_to(REF[j] * alpha, (len(v), 2))
                gap = evaluate(l, point) - evaluate(r, point)
                diagnostics["spoke"] = np.maximum(diagnostics["spoke"], maximum(gap))
            x = REF[l] * 0.2 + REF[r] * 0.3
            result = 0.0
            for axis in (0, 1):
                shift = inv[:, :, axis] * 1.0e-4
                result = result + (
                    evaluate(j, x + shift)[:, axis] - evaluate(j, x - shift)[:, axis]
                ) / (2.0e-4 * span[:, None, None])
            diagnostics["divergence"] = np.maximum(
                diagnostics["divergence"], maximum(result)
            )
    audit = {
        m: {k: float(v[i]) for k, v in diagnostics.items()}
        for i, m in enumerate(METHODS)
    }
    details = {
        "residual": matrix_residual,
        "peak_flux": describe(d, peak[1]),
        "skinniest": describe(d, int(np.argmax(audit_geometry(d)))),
    }
    if native:
        details["centroid_transfer"] = {
            "unit_difference": raw[0],
            "cell": describe(d, raw[1]),
        }
    return output, vertex, audit, details
