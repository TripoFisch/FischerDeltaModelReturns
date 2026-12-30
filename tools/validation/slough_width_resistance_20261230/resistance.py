"""Pressure redistribution with a fixed mean resistance budget."""
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import splu
from shear import incidence, coefficients, G

from bank_terms import terms
from shear import DT

MODES = ("identity", "depart", "half", "double", "mirror", "delay")


def prepare(net, mode, bank):
    assert mode in MODES
    source = mode if mode in ("half", "double") else "expansion"
    supported, _, k = terms(net, source, bank)
    ix = np.flatnonzero(k.any(axis=1))
    length, width, area, rough = [net[key][ix] for key in ("length", "width", "area", "n")]
    radius = area / net["perimeter"][ix]
    base = rough**2 * length / (area**2 * radius**(4/3))
    directional = k[ix]
    common = directional.mean(axis=1)
    # Passive redistribution is only meaningful if original drag covers the budget.
    assert np.all(base > common) and np.all(common >= 0)
    qref = net["abs_flow"][ix]
    assert np.all(qref > 0)
    tau = width * area / qref
    static = np.zeros_like(directional)
    delayed = np.zeros_like(common)
    if mode == "delay":
        static[:] = -common[:, None]
        delayed[:] = common
    elif mode != "identity":
        static = directional - common[:, None]
        if mode == "mirror":
            static = static[:, ::-1]
    assert np.all(base[:, None] + static > 0.)
    return ix, base, static, delayed, tau, dict(supported=supported, fraction=(common / base).tolist(),
        channels=[int(net["codes"][j]) for j in ix], seconds=tau.tolist())


def close(free_q, response, previous, static, delayed, tau):
    # Eliminate the implicit exchange state first, then solve for corrected flow.
    weight = DT / (DT + tau)
    q = free_q.copy()
    for iteration in range(1, 13):
        s = previous + weight * (q - previous)
        a = np.where(q >= 0., static[:, 0], static[:, 1]) * abs(q)
        b = delayed * abs(s)
        delta = a * q + b * s
        residual = q - free_q + response @ delta
        if np.max(abs(residual)) < 1.e-10:
            return q, s, delta, iteration
        slope = 2 * (a + weight * b)
        q -= np.linalg.solve(np.eye(len(q)) + response * slope, residual)
    raise ArithmeticError("nonlinear pressure update failed")


def budget(q, previous, s, base, static, delayed, tau):
    # Power is head times discharge. A signed perturbation may return work.
    # Check total physical drag and the cubic storage potential, never just the perturbation.
    steady = (base + np.where(q >= 0., static[:, 0], static[:, 1])) * abs(q)**3
    work = DT * (steady + delayed * s * abs(s) * q)
    store = (tau * delayed / 3.) * (abs(s)**3 - abs(previous)**3)
    dissipation = DT * (steady + delayed * abs(s)**3)
    implicit = work - store - dissipation
    tol = 1.e-10 * np.maximum(1., abs(work) + abs(store) + abs(dissipation))
    assert np.all(implicit >= -tol) and np.all(dissipation >= 0.)
    return np.array([work.sum(), store.sum(), dissipation.sum(), implicit.sum()])


def solve(net, q, picks, fractions, mode, bank):
    B, mass, free, cap = incidence(net)
    D = B.T.tocsr()
    inertia, drag, _, _ = coefficients(net)
    total = inertia
    y = 1. / (total + drag)
    linear = splu((B @ diags(y) @ D + diags(mass)).tocsc()).solve
    active, base, static, delayed, tau, meta = prepare(net, mode, bank)
    memory = q[0, active].copy()
    energy = np.zeros(4)
    if len(active):
        # Static pressure response to one metre of resistance on each active edge.
        columns = B[:, active].toarray() * y[active]
        influence = linear(columns)
        edges = D[active]
        response = np.diag(y[active]) - columns.T @ influence
        assert np.linalg.eigvalsh(response).min() > 0.
    head = np.zeros(len(mass))
    flow = np.zeros(len(total))
    height = np.zeros(len(free))
    delta = np.zeros_like(height)
    loss = np.zeros_like(flow)
    start, end = net["start"][picks], net["end"][picks]
    gain = cap[picks] / DT
    result = np.zeros(((len(q) - 1) // 3, len(picks), 2))
    peak = balance = momentum = 0.
    iterations = 0
    for step in range(1, len(q)):
        applied = total * flow
        h = linear(mass * head - B @ (y * applied))
        if len(active):
            qfree = q[step, active] + y[active] * (applied[active] + edges @ h)
            v, s, loss[active], count = close(qfree, response, memory, static, delayed, tau)
            energy += budget(v, memory, s, base, static, delayed, tau)
            memory = s
            h += influence @ loss[active]
            iterations = max(iterations, count)
        drop = D @ h
        new = y * (applied - loss + drop)
        predicted = np.zeros_like(new)
        if len(active):
            assert np.max(abs(q[step, active] + new[active] - v)) < 1.e-8
            corrected = q[step, active] + new[active]
            predicted[active] = (np.where(corrected >= 0, static[:, 0], static[:, 1]) * abs(corrected) * corrected
                                 + delayed * s * abs(s))
        residual = total * new - applied + drag * new - drop + predicted
        balance = max(balance, float(np.max(abs(mass * (h - head) + B @ new))))
        momentum = max(momentum, float(np.max(abs(residual))))
        peak = max(peak, float(np.max(abs(h))))
        if step % 3 == 0:
            delta[free] = h - head
            height[free] = h
            row = result[step // 3 - 1]
            row[:, 0] = new[picks] + gain * ((1 - fractions) * delta[start] - fractions * delta[end])
            row[:, 1] = (1 - fractions) * height[start] + fractions * height[end]
        head, flow = h, new
    assert balance < 1.e-7 and momentum < 1.e-8 and np.isfinite(result).all()
    return result, dict(mass=balance, momentum=momentum, largest_m=peak, safe=bool(peak <= .1),
                        iterations=iterations, energy_GJ=(energy * G * 1.e-6).tolist(), profile=meta)
