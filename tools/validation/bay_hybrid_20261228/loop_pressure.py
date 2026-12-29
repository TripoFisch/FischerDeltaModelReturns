"""A sensitivity of loop currents, constrained to have zero divergence."""

import numpy as np
from collections import deque
from scipy.linalg import solve
from resistance_hypothesis import area_at


def basis(up, dn):
    # Fundamental cycles from a spanning forest. Each column adds a positive
    # flow through a new chord and returns it along the unique tree path.
    tree = [[] for _ in range(int(max(max(up), max(dn))) + 1)]
    m = len(up)
    cols = []
    for j, (u, d) in enumerate(zip(up, dn, strict=True)):
        route = {d: None}
        todo = deque([d])
        while todo and u not in route:
            k = todo.popleft()
            for i, edge, sign in tree[k]:
                if i not in route:
                    route[i] = (k, edge, sign)
                    todo.append(i)
        if u not in route:
            tree[u].append((d, j, 1.0))
            tree[d].append((u, j, -1.0))
        else:
            col = np.zeros(m)
            col[j] = 1.0
            current = u
            while current != d:
                current, edge, sign = route[current]
                col[edge] = sign
            cols.append(col)
    incidence = np.zeros((len(tree), m))
    incidence[up, np.arange(m)] += 1
    incidence[dn, np.arange(m)] -= 1
    matrix = np.stack(cols, 1) if cols else np.zeros((m, 0))
    assert not (incidence @ matrix).any()
    return matrix, incidence


def component(matrix, target):
    active = np.zeros(len(matrix), bool)
    active[target] = True
    while True:
        cols = matrix[active].any(0)
        rows = matrix[:, cols].any(1)
        if (rows == active).all() or not rows.any():
            return np.flatnonzero(rows), matrix[rows][:, cols]
        active = rows


def project(C, weights, force, previous, impulse):
    if not C.shape[1]:
        return np.zeros_like(weights)
    matrix = (C.T * weights) @ C
    rhs = C.T @ (impulse * previous - force)
    z = solve(matrix, rhs, assume_a="pos", check_finite=False)
    return C @ z


def factors(net, index, vol):
    length, rough, per = [], [], []
    for col, j in enumerate(index):
        u, d, L, n, sections = net.channels[j]
        area = vol[:, col] / L
        p = []
        for sec in sections:
            z, b, curve = sec
            s = area_at(sec, np.asarray(z))
            p.append(np.interp(area, s, curve))
        per.append(np.median(np.array(p), axis=0))
        length.append(L)
        rough.append(n)
    L = np.array(length)
    n = np.array(rough)
    A = vol / L
    radius = A / np.stack(per, axis=1)
    assert min(A.min(), radius.min(), n.min()) > 0 and np.isfinite(radius).all()
    return L, n, A, radius


def trailing(q, n=300):
    # Only the preceding samples. The current sample does not enter.
    c = np.vstack([np.zeros(q.shape[1]), q.cumsum(axis=0)])
    return (c[n:-1] - c[: -n - 1]) / n


def correction(C, q, length, extra, man, area, radius, dt, arm):
    v = q[300:]
    friction = man**2 * length / area**2 / radius ** (4.0 / 3.0)
    impulse = length / (9.81 * area * dt)
    anomaly = v - trailing(q)
    net = v * abs(v) - trailing(q * abs(q))
    tide = anomaly * abs(anomaly)
    drag = friction * extra / length
    inertia = impulse * extra / length
    if arm in ("static", "dynamic"):
        head = drag * tide
        resistance = drag * 2 * abs(anomaly)
    elif arm in ("bothterms", "tidaldrag"):
        head = drag * net
        resistance = drag * 2 * abs(v)
    else:
        head = np.zeros_like(v)
        resistance = np.zeros_like(v)
    if arm in ("bothterms", "inertial"):
        head += inertia * (v - q[299:-1])
        impulse = impulse + inertia
    assert arm in ("static", "dynamic", "tidaldrag", "inertial", "bothterms", "zero")
    w = impulse + 2 * friction * abs(v) + resistance
    dq = np.zeros_like(v)
    assert np.isfinite(w).all() and np.min(w) > 0 and np.isfinite(head).all()
    for t in range(len(dq)):
        dq[t] = project(
            C, w[t], head[t], dq[t - 1], 0.0 if arm == "static" else impulse[t]
        )
    work = (dq * head).sum(1)
    if arm == "static":
        assert max(work) <= 1.0e-10
    penalty = ((w - impulse) * dq * dq).sum(1)
    assert min(penalty) >= 0.0
    return dq, dict(
        max_abs=float(abs(dq).max()),
        head_work=float(work.sum()),
        positive_dissipation=float(penalty.sum()),
    )
