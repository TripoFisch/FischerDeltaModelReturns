"""A locally divergence-free triangular vector response to each shared normal flux."""

from types import SimpleNamespace

import numpy as np
from edge_profile import exchange, trace
from receipts import require

NODES = np.arange(3)
NEXT = (NODES + 1) % 3
LAMBDA = np.vstack((np.eye(3), 0.5 * (np.eye(3) + np.eye(3)[NEXT])))


def dot(a, b):
    return np.sum(a * b, axis=-1)


def rotate(z):
    return np.stack((z[..., 1], -z[..., 0]), axis=-1)


def cross(a, b):
    return dot(a, rotate(b))


def magnitude(v):
    return np.sqrt(dot(v, v))


def maximum(v):
    return float(np.max(v, initial=0.0))


def samples(points):
    return np.concatenate((points, 0.5 * (points + points[:, NEXT])), axis=1)


def controls(s):
    target = s.copy()
    target[:, 3:] = 2 * s[:, 3:] - 0.5 * (s[:, :3] + s[:, NEXT])
    return target


def outer(a, b):
    return a[..., None] * b[..., None, :]


def indices(reach, cells, nodes):
    lookup = reach.mesh.tri[cells, :, None] == nodes[:, None, :]
    require(np.all(lookup.sum(1) == 1), "unowned vertex")
    i, j = np.argmax(lookup, axis=1).T
    return np.column_stack((i, j, 3 + np.where((i + 1) % 3 == j, i, j)))


def bubble(grad, normal, first, last):
    """Streamfunction lambda[first]² lambda[last], scaled to unit endpoint normal flux."""
    row = np.arange(len(grad))
    x = LAMBDA[:, first].T
    y = LAMBDA[:, last].T
    gx = grad[row, first]
    gy = grad[row, last]
    ux = rotate(gx)
    uy = rotate(gy)
    scale = dot(uy, normal)
    require(np.min(abs(scale)) > 0, "bad normal")
    value = (2 * x * y)[..., None] * ux[:, None, :] + (x * x)[..., None] * uy[:, None, :]
    deriv = 2 * (
        y[..., None, None] * outer(ux, gx)[:, None]
        + x[..., None, None] * (outer(ux, gy) + outer(uy, gx))[:, None]
    )
    return value / scale[:, None, None], deriv / scale[:, None, None, None]


def bern2(samples):
    t = samples.copy()
    t[:, 2] = 2 * t[:, 2] - 0.5 * (t[:, 0] + t[:, 1])
    return t


def elevate(c, h):
    """Multiply a quadratic Bernstein trace, ordered 0,1,mix, by an affine depth."""
    x, y, z = c.T
    a, b = h.T
    return np.stack((x * a, (x * b + 2 * z * a) / 3, (2 * z * b + y * a) / 3, y * b), axis=1)


def seam_jump(first, second, n):
    a, b = first.h, second.h
    tangent = rotate(n)
    t1 = dot(first.p, tangent[:, None, :])
    t2 = dot(second.p, tangent[:, None, :])
    up = elevate(bern2(t1), b[:, :2]) - elevate(bern2(t2), a[:, :2])
    low = elevate(bern2(a), b[:, :2])
    require(np.all(low > 0), "bad jump depth")
    return maximum(abs(up / low)), maximum(abs(t1 / a - t2 / b))


def swirl(grad):
    """Curl of the three-coordinate bubble. Unit maximum vector on the six sample nodes."""
    value = np.zeros((6, 2))
    deriv = np.zeros((6, 2, 2))
    for k in NODES:
        a, b = (k + 1) % 3, (k + 2) % 3
        x, y = LAMBDA[:, a], LAMBDA[:, b]
        value += (x * y)[:, None] * rotate(grad[k])
        deriv += outer(rotate(grad[k]), x[:, None] * grad[b] + y[:, None] * grad[a])
    peak = maximum(magnitude(value))
    return value / peak, deriv / peak


class Lifting:
    def __init__(self, g, coast):
        self.coast = coast
        self.reach = c = g.coast if coast else g.bay
        tri = c.mesh.tri
        xy = c.xy[tri]
        d = xy[:, NEXT] - xy
        area = cross(d[:, 0], d[:, 1])
        require(np.min(abs(area)) > 0, "degenerate element")
        self.N = rotate(d) * np.sign(area)[:, None, None]
        self.inv = np.linalg.pinv(self.N)
        self.grad = -self.N[:, [1, 2, 0]] / abs(area)[:, None, None]
        side = g.receive if coast else g.join
        block = g.parts[int(coast)]
        nodes = side.nodes.copy()
        if coast:
            nodes[g.swap] = nodes[g.swap, ::-1]
        n = self.normal = np.column_stack((g.join.nx[:, 0], g.join.ny[:, 0]))
        self.L = side.L
        self.cells = side.owner - c.offset
        self.seam_slots = indices(c, self.cells, nodes)
        i, j, _ = self.seam_slots.T
        self.values, self.derivatives = zip(
            bubble(self.grad[self.cells], n, i, j),
            bubble(self.grad[self.cells], n, j, i),
            strict=True,
        )
        self.first = block.owner - c.offset
        self.second = block.neighbor - c.offset
        self.left = indices(c, self.first, block.nodes)
        self.right = indices(c, self.second, block.nodes)
        self.incident = np.full((c.count, 3), g.n_edge, dtype=int)
        self.sign = np.zeros((c.count, 3))
        start = len(g.parts[0].L) if coast else 0
        sl = self.interior = slice(start, start + len(block.L))
        interior = np.arange(sl.start, sl.stop)
        self.incident[self.first, self.left[:, 2] - 3] = interior
        self.sign[self.first, self.left[:, 2] - 3] = 1.0
        self.incident[self.second, self.right[:, 2] - 3] = interior
        self.sign[self.second, self.right[:, 2] - 3] = -1.0
        self.incident[self.cells, self.seam_slots[:, 2] - 3] = np.arange(g.pair.start, g.pair.stop)
        self.sign[self.cells, self.seam_slots[:, 2] - 3] = -1.0 if coast else 1.0
        self.shared = np.zeros_like(self.sign, dtype=bool)
        self.shared[self.cells, self.seam_slots[:, 2] - 3] = True
        if coast:
            ocean = g.ocean.owner - c.offset
            pos = indices(c, ocean, g.ocean.nodes)[:, 2] - 3
            self.incident[ocean, pos] = np.arange(g.open.start, g.open.stop)
            self.sign[ocean, pos] = 1.0
        require(
            np.sum(self.sign == 0) == c.walls + (0 if coast else len(g.inlet.L)),
            "incomplete incidence",
        )
        self.unmarked = np.all(~self.shared, axis=1)

    def vector(self, g, f, F, delta, target, interior=None):
        # Positive outward, in integrated water units. Closed faces use a zero sentinel.
        q = np.r_[delta, 0.0]
        if self.coast:
            q[g.pair] = F - f.coast
        outward = self.sign * q[self.incident]
        v = np.einsum("tij,tj->ti", self.inv, outward)
        base_error = maximum(abs(dot(self.N, v[:, None, :]) - outward))
        require(base_error <= 1e-6, "no constant lift")
        remainder = target[:, :2] - dot(self.normal, v[self.cells])[:, None]
        change = np.repeat(v[:, None, :], 6, axis=1)
        derivative = np.zeros((len(v), 6, 2, 2))
        for weight, term, slope in zip(remainder.T, self.values, self.derivatives, strict=True):
            np.add.at(change, self.cells, weight[:, None, None] * term)
            np.add.at(derivative, self.cells, weight[:, None, None, None] * slope)
        if interior is not None:
            for cell, amplitude in interior.items():
                shape, slope = swirl(self.grad[cell])
                change[cell] += amplitude * shape
                derivative[cell] += amplitude * slope
        # Verify every edge at both endpoints and midpoint, including all closed boundaries.
        error = base_error
        for slot, other in zip(NODES, NEXT, strict=True):
            normal = self.N[:, slot]
            for at in (slot, other, slot + 3):
                residual = abs(dot(normal, change[:, at]) - outward[:, slot])
                residual[self.shared[:, slot]] = 0.0
                error = max(error, maximum(residual))
        profile = change[self.cells[:, None], self.seam_slots]
        point = maximum(abs(dot(profile, self.normal[:, None, :]) - target) * self.L[:, None])
        div = maximum(abs(np.trace(derivative, axis1=-2, axis2=-1)))
        require(point <= 1e-6 and error <= 1e-6 and div <= 1e-9, "uncertified spatial lift")
        return change, derivative, {"nonjoin": error, "seam": point, "divergence": div}

    def velocity(self, g, f, i, change, derivative):
        tri = self.reach.mesh.tri
        u, v, z = self.reach.state[i]
        h = (self.reach.mesh.depth + z)[tri]
        vel = np.stack((u[tri], v[tri]), axis=-1)
        speed0 = maximum(np.hypot(u, v))
        gradient = np.einsum("tni,tnj->tij", vel, self.grad)
        gp = np.linalg.norm(gradient, axis=(1, 2))
        slope0 = maximum(gp)
        changed = np.max(abs(change), axis=(1, 2)) > 0
        dry = h.min(1) <= 0
        dry_edit = int(np.sum(dry & changed))
        # Do not divide by a dry depth. Any altered dry cell fails independently.
        height = h.copy()
        height[dry] = 1.0
        grad_h = np.einsum("tn,tnj->tj", height, self.grad)
        hs = samples(height)
        physical = hs[..., None] * samples(vel) + change
        coefficients = controls(physical)
        valid = changed & ~dry
        sample_speed = magnitude(physical[valid]) / hs[valid]
        bound_speed = magnitude(coefficients[valid]) / hs[valid]
        # grad(U + D/H) = grad(U) + (H grad(D) - D tensor grad(H)) / H².
        H = hs[valid]
        numerator = (
            (H * H)[..., None, None] * gradient[valid, None, :, :]
            + H[..., None, None] * derivative[valid]
            - outer(change[valid], grad_h[valid, None, :])
        )
        sample_gradient = np.linalg.norm(numerator, axis=(-1, -2)) / (H * H)
        denom = controls(H * H)
        require(np.min(denom, initial=1.0) > 0, "nonpositive denominator")
        bound_gradient = np.linalg.norm(controls(numerator), axis=(-1, -2)) / denom
        # Interior tangent jump is bounded by the norm of the complete vector jump.
        left = change[self.first[:, None], self.left]
        right = change[self.second[:, None], self.right]
        wet = ~(dry[self.first] | dry[self.second])
        edge_h = hs[self.first[:, None], self.left]
        edge_change = (left - right)[wet]
        sample_jump = magnitude(edge_change) / edge_h[wet]
        upper_jump = magnitude(bern2(edge_change)) / edge_h[wet]
        closed = np.zeros(len(tri), bool) if self.coast else g.inside
        near = np.zeros(len(tri), bool)
        for cells in (self.first, self.second):
            near[cells[f.fast[self.interior]]] = True
        gate_change = maximum(abs(change[closed]))
        nearby = maximum(magnitude(controls(change[near & ~dry])) / hs[near & ~dry])
        upper = max(1.0, maximum(bound_speed) / speed0)
        steep = max(1.0, maximum(bound_gradient) / slope0)
        jump = maximum(upper_jump) / speed0
        ratio = {
            "speed_lower": max(maximum(magnitude(vel[~changed])), maximum(sample_speed)) / speed0,
            "speed": upper,
            "slope_lower": max(maximum(gp[~changed]), maximum(sample_gradient)) / slope0,
            "slope": steep,
            "jump_lower": maximum(sample_jump) / speed0,
            "jump": jump,
            "gate": gate_change,
            "dry": dry_edit,
            "near": nearby,
            "changed": int(changed.sum()),
            "protected_cells": int(near.sum()),
            "touched": int(np.sum(near & changed)),
            "max_change": maximum(magnitude(controls(change[valid])) / hs[valid]),
            "screen": bool(
                upper <= 2 and steep <= 2 and jump <= 1 and dry_edit == 0 and gate_change == 0
            ),
        }
        upper_by_cell = (
            np.max(np.linalg.norm(controls(numerator), axis=(-1, -2)) / denom, axis=1) / slope0
        )
        wall = np.any(self.sign == 0, axis=1)[valid]
        opening = (~self.unmarked)[valid]
        ratio.update(
            slope_opening=maximum(upper_by_cell[opening]),
            slope_other=maximum(upper_by_cell[~(wall | opening)]),
            slope_wall=maximum(upper_by_cell[wall & ~opening]),
        )
        face = SimpleNamespace(
            h=hs[self.cells[:, None], self.seam_slots],
            p=physical[self.cells[:, None], self.seam_slots],
            speed=speed0,
        )
        return face, ratio


def lift(g, f, i, F, delta, grids, locked=None, target_override=None, interior=None):
    b, c, y, z, target = trace(g, f, i, F)
    if target_override is not None:
        target = target_override
    if locked is not None:
        left, right = locked
        if maximum(abs(y[left & right] - z[left & right]) * b.L[left & right, None]) > 1e-6:
            from project import Rejected

            raise Rejected("conflicting profiles")
        target[left] = y[left]
        target[right] = z[right]
    result = exchange(b, c, target, F)
    output = []
    for block, original in zip(grids, (y, z), strict=True):
        v, d, checks = block.vector(
            g, f, F, delta, target - original, interior if block.coast else None
        )
        face, metrics = block.velocity(g, f, i, v, d)
        output.append(face)
        result[block.reach.key] = checks | metrics
    error = maximum(abs(dot(output[0].p - output[1].p, grids[0].normal[:, None, :])) * b.L[:, None])
    jump, sample = seam_jump(*output, grids[0].normal)
    peak = max(o.speed for o in output)
    result.update(
        seam=error,
        jump=jump / peak,
        jump_lower=sample / peak,
        screen=bool(
            result["bay"]["screen"] and result["coast"]["screen"] and error <= 1e-6 and jump <= peak
        ),
    )
    return result
