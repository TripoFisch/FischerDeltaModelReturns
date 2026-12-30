"""Passive pressure corrections for mapped expansions and variable width."""
import json
from pathlib import Path

import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import splu

from shear import coefficients, incidence, DT, G

BANKS = Path(__file__).resolve().parents[1] / "slough_planform_20261230/widths.json"
MODES = ("identity", "expansion", "half", "double", "flipped", "inertia", "drag")


def terms(net, mode, survey):
    m = coefficients(net)[0]
    extra = np.zeros_like(m)
    k = np.zeros((len(m), 2))
    codes = list(net["codes"])
    scale = {"half": "0.5", "double": "2.0"}.get(mode, "1.0")
    supported = []
    for code, row in survey["stations"].items():
        records = row["profiles"]
        if any(r["reasons"] for r in records.values()):
            continue
        i = codes.index(int(code))
        supported.append(int(code))
        r = records[scale]
        w = np.asarray([x for x in r["widths_m"] if x is not None])
        ratio = w.mean() / w
        area = net["area"][i]
        if mode == "identity":
            continue
        if mode == "inertia":
            extra[i] = max(0., ratio.mean() - 1.) * m[i]
        elif mode == "drag":
            radius = area / net["perimeter"][i]
            base = net["n"][i]**2 * net["length"][i] / (area**2 * radius**(4/3))
            k[i] = max(0., np.mean(ratio**2) - 1.) * base
        else:
            assert mode in ("expansion", "half", "double", "flipped")
            direction = r["forward_reverse"]
            k[i] = np.asarray(direction[::-1] if mode == "flipped" else direction) / (2 * G * area**2)
    return supported, extra, k


def nonlinear(free_q, response, k):
    v = free_q.copy()
    for iteration in range(1, 13):
        c = np.where(v >= 0, k[:, 0], k[:, 1]) * abs(v)
        loss = c * v
        residual = v - free_q + response @ loss
        if np.max(abs(residual)) < 1.e-10:
            return loss, iteration
        v -= np.linalg.solve(np.eye(len(c)) + response * (2 * c), residual)
    raise ArithmeticError("implicit head loss did not converge")


def solve(net, q, picks, fractions, extra, k):
    B, mass, free, cap = incidence(net)
    D = B.T.tocsr()
    inertia, drag, _, _ = coefficients(net)
    total = inertia + extra
    y = 1. / (total + drag)
    linear = splu((B @ diags(y) @ D + diags(mass)).tocsc()).solve
    active = np.flatnonzero(np.any(k, axis=1))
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
    peak = balance = momentum = dissipation = 0.
    iterations = 0
    for step in range(1, len(q)):
        applied = total * flow - extra * (q[step] - q[step - 1])
        h = linear(mass * head - B @ (y * applied))
        if len(active):
            qfree = q[step, active] + y[active] * (applied[active] + edges @ h)
            loss[active], count = nonlinear(qfree, response, k[active])
            h += influence @ loss[active]
            iterations = max(iterations, count)
        drop = D @ h
        new = y * (applied - loss + drop)
        physical = q[step] + new
        predicted = np.where(physical >= 0., k[:, 0], k[:, 1]) * abs(physical) * physical
        residual = total * new - applied + drag * new - drop + predicted
        power = physical @ loss
        assert power >= -1.e-11
        dissipation += power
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
                        iterations=iterations, dissipated_GJ=float(dissipation * DT * G * 1.e-6))


def read():
    return json.loads(BANKS.read_bytes())
