"""Potential reconstruction on a barycentric split of the entire wet graph."""

import numpy as np

SIDES = np.asarray([[1, 2], [2, 0], [0, 1]])
METHODS = ("area", "mean", "zero", "endpoint", "mute")


def rotate(v):
    return np.stack((v[:, 1], -v[:, 0]), axis=1)


def twist(v):
    return -rotate(v)


def dot(a, b):
    return np.einsum("kd,kd...->k...", a, b)


def cubic(xy):
    x, y = xy.T
    a = np.zeros(len(x))
    b = np.ones(len(x))
    return np.stack(
        [
            np.column_stack(cols)
            for cols in (
                (
                    b,
                    x,
                    y,
                    x * x,
                    x * y,
                    y * y,
                    x * x * x,
                    x * x * y,
                    x * y * y,
                    y * y * y,
                ),
                (a, b, a, 2 * x, y, a, 3 * x * x, 2 * x * y, y * y, a),
                (a, a, b, a, x, 2 * y, a, x * x, 2 * x * y, 3 * y * y),
            )
        ],
        axis=1,
    )


def nodal(d, u, weight):
    count = len(d.xy)
    v = np.zeros((count, 2, u.shape[-1]))
    den = np.zeros(count)
    for i in range(3):
        np.add.at(v, d.tri[:, i], u * weight[:, None, None])
        np.add.at(den, d.tri[:, i], weight)
    v /= np.maximum(den, 1.0e-20)[:, None, None]
    # Tangent-only correction at stationary shorelines. A corner generally
    # admits no nonzero vector that is tangent to both adjacent shore faces.
    shore = d.edges[d.shore]
    n = d.normal[d.shore] / d.width[d.shore, None]
    mat = np.zeros((count, 2, 2))
    for j in (0, 1):
        np.add.at(mat, shore[:, j], n[:, :, None] * n[:, None, :])
    constrained = np.unique(shore)
    eigen, basis = np.linalg.eigh(mat[constrained])
    keep = eigen < 1.0e-16
    transform = (basis * keep[:, None, :]) @ basis.transpose(0, 2, 1)
    v[constrained] = transform @ v[constrained]
    return v


def shapes(d, u):
    area = nodal(d, u, d.double)
    mean = nodal(d, u, np.ones(d.size))
    zero = np.zeros_like(area)
    vert = np.stack([area, mean, zero, area, zero], axis=2)
    # The same midpoint vector controls both traces of each edge.
    mid = u[d.first // 3].copy()
    j = d.internal
    mid[j] = 0.5 * (mid[j] + u[d.second[j] // 3])
    midpoint = np.stack(
        [mid, mid, mid, area[d.edges].mean(axis=1), np.zeros_like(mid)], axis=2
    )
    index = np.full(3 * d.size, -1)
    index[d.first] = np.arange(len(d.first))
    index[d.second[j]] = j
    assert np.min(index) >= 0
    return vert, midpoint, index.reshape(-1, 3)


def polynomial(v, u, nodes, mid):
    k = len(v)
    A = np.zeros((k, 30, 30))
    b = np.zeros((k, 30, *nodes.shape[-2:]))
    i = 0
    for j, (l, r) in enumerate(SIDES):
        part = slice(j * 10, (j + 1) * 10)
        for point in (l, r):
            A[:, i : i + 3, part] = cubic(v[:, point])
            # The local potential offsets are arbitrary. Adjacent triangles
            # need only agree on the potential difference across an edge.
            b[:, i] = dot(v[:, point], twist(u))[:, None, :]
            b[:, i + 1 : i + 3] = twist(nodes[:, point])
            i += 3
        normal = rotate(v[:, r] - v[:, l])
        A[:, i, part] = dot(normal, cubic(0.5 * (v[:, r] + v[:, l]))[:, 1:])
        b[:, i] = dot(normal, twist(mid[:, j]))
        i += 1
    centre = cubic(np.zeros((k, 2)))
    for j in (1, 2):
        A[:, i : i + 3, 10 * j : 10 * j + 10] = centre
        A[:, i : i + 3, :10] = -centre
        i += 3
    for j in range(3):
        # Side k is opposite vertex k. Two remaining pieces share spoke j.
        l, r = SIDES[j]
        q = dot(rotate(v[:, j]), cubic(0.5 * v[:, j])[:, 1:])
        A[:, i, l * 10 : l * 10 + 10] = q
        A[:, i, r * 10 : r * 10 + 10] = -q
        i += 1
    assert i == 30
    table = np.linalg.solve(A, b.reshape(k, 30, -1))
    check = float(abs(A @ table - b.reshape(k, 30, -1)).max())
    return table.reshape(k, 3, 10, *b.shape[-2:]), check


def field(c, x):
    return rotate(np.einsum("kdb,kbmn->kdmn", cubic(x)[:, 1:], c))


def maximum(a):
    return np.max(abs(a), axis=tuple(i for i in range(a.ndim) if i != a.ndim - 2))


def compute(d, u):
    vertex, midpoint, ids = shapes(d, u)
    output = np.zeros((d.size, 2, len(METHODS), u.shape[-1]))
    diagnostics = {
        k: np.zeros(len(METHODS))
        for k in ("shared_trace", "flux", "bank", "divergence", "spoke")
    }

    def update(name, value):
        diagnostics[name] = np.maximum(diagnostics[name], maximum(value))

    matrix_residual = 0.0
    is_bank = np.zeros(len(d.first), bool)
    is_bank[d.shore] = True
    for begin in range(0, d.size, 96):
        sub = slice(begin, begin + 96)
        tri = d.tri[sub]
        pos = d.xy[tri]
        span = np.max(d.width[ids[sub]], axis=1)
        v = (pos - pos.mean(axis=1)[:, None, :]) / span[:, None, None]
        corners, controls = vertex[tri], midpoint[ids[sub]]
        a, err = polynomial(v, u[sub], corners, controls)
        matrix_residual = max(matrix_residual, err)
        # Gradient at the centroid is identical from each piece.
        output[sub] = rotate(a[:, 0, 1:3])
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
                x = v[:, l] * (1.0 - fraction) + v[:, r] * fraction
                value = field(a[:, j], x)
                reference = (
                    fa * (1 - fraction) * (1 - 2 * fraction)
                    + fb * fraction * (2 * fraction - 1)
                    + fm * 4 * fraction * (1 - fraction)
                )
                update("shared_trace", value - reference)
                normal_velocity = dot(n, value)
                update("bank", np.where(is_bank[ii, None, None], normal_velocity, 0.0))
                trace.append(normal_velocity)
            moment = (trace[0] + 4.0 * trace[2] + trace[4]) / 6.0
            update(
                "flux", (moment - dot(n, u[sub])[:, None, :]) * d.width[ii, None, None]
            )
            for alpha in (0.0, 0.238, 0.5, 0.910, 1.0):
                point = v[:, j] * alpha
                update("spoke", field(a[:, l], point) - field(a[:, r], point))
            x = v[:, l] * 0.2 + v[:, r] * 0.3
            result = 0.0
            for axis in (0, 1):
                delta = 1.0e-4 * np.eye(2)[axis]
                result = result + (
                    field(a[:, j], x + delta)[:, axis]
                    - field(a[:, j], x - delta)[:, axis]
                ) / (2.0e-4 * span[:, None, None])
            update("divergence", result)
    audit = {
        m: {k: float(v[i]) for k, v in diagnostics.items()}
        for i, m in enumerate(METHODS)
    }
    return output, vertex, audit, matrix_residual
