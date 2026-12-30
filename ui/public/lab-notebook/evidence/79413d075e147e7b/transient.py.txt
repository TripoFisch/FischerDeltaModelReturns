"""Solve the flow change across an island and its pressure response through a tidal network."""

import numpy as np
from scipy.sparse import csc_matrix, diags
from scipy.sparse.linalg import splu

G = 9.80665
DT = 300.0
MODES = ("identity", "single", "scaled", "fixed", "moving", "volume", "ports", "west")


def coeff(l, a, w, n, shape):
    radius = shape * a / (w + 2 * a / w)
    return l / (G * a * DT), l * n**2 / (a * a * radius ** (4 / 3))


def geometry(x, q, stage, volume, path):
    # The common approach is traversed once. Arches of the same equivalent
    # single route have half of its discharge and equal pressure drop.
    k = list(x["codes"]).index(172)
    length = x["length"][k]
    a0 = x["area"][k]
    w0 = x["width"][k]
    n = x["n"][k]
    shape = (w0 + 2 * a0 / w0) / x["perimeter"][k]
    legs = [path["paths"][s] for s in ("approach", "east", "west")]
    L, A, W = [
        np.array([leg[name] for leg in legs])
        for name in ("length_m", "area_m2", "width_m")
    ]
    steady = length * a0
    surface = length * w0
    sizes = np.full((len(q), len(MODES), 3), np.nan)
    inert = sizes.copy()
    resist = sizes.copy()
    length1 = L[0] + np.average(L[1:], weights=A[1:])
    for j, l in enumerate((length, length1)):
        m, r = coeff(l, steady / l, surface / l, n, shape)
        inert[:, j] = [0, 2 * m, 2 * m]
        resist[:, j] = [0, 4 * r, 4 * r]
        sizes[:, j] = [0, steady / 2, steady / 2]
    for j, name in enumerate(MODES[2:], 2):
        a = A + W * stage[:, None]
        w = W
        if name == "scaled":
            a = A * (steady / (A @ L))
            w = W * (surface / (W @ L))
        if name == "fixed":
            a = A + W * stage.mean()
        if name == "volume":
            a *= (volume / (a @ L))[:, None]
            w = W * (surface / (W @ L))
        assert np.min(a) > 0
        inert[:, j], resist[:, j] = coeff(L, a, w, n, shape)
        sizes[:, j] = a * L
    assert np.all(resist[:, 2:] > 0) and np.isfinite(inert).all()
    ratio = sizes.sum(axis=2) / volume[:, None]
    return inert, resist, ratio


def operator(x, alpha):
    # Split channel 30 without an extra reservoir. The two-port load
    # is the response to unit withdrawals on the two possible routes.
    k = list(x["codes"]).index(172)
    main = list(x["codes"]).index(30)
    u, v = x["start"], x["end"]
    n = len(x["boundary"])
    assert 0 < alpha < 1 and v[k] == u[main]
    cap = np.bincount(
        np.r_[u, v], weights=np.tile(x["width"] * x["length"] / 2, 2), minlength=n
    )
    cap = np.r_[cap, 0.0]
    U, V = np.r_[u, n], np.r_[v, v[main]]
    V[main] = n
    m = len(U)
    incidence = csc_matrix(
        (
            np.tile([1.0, -1.0], (m, 1)).ravel(),
            (np.column_stack((U, V)).ravel(), np.arange(m).repeat(2)),
        ),
        shape=(n + 1, m),
    )
    free = np.r_[(~x["boundary"].astype(bool)) & (cap[:-1] > 0), True]
    B = incidence[free].tocsr()
    D = B.T.tocsr()
    C = cap[free] / DT
    l, a = x["length"], x["area"]
    inertia = l / (G * DT * a)
    drag = (
        2 * x["abs_flow"] * l * x["n"] ** 2 / (a * a * (a / x["perimeter"]) ** (4 / 3))
    )

    def split(z):
        b = np.r_[z, z[main] * (1 - alpha)]
        b[main] *= alpha
        return b

    y = 1 / (split(inertia) + split(drag))
    y[k] = 0
    memory = split(inertia) * y
    matrix = (B @ diags(y) @ D + diags(C)).tocsc()
    solve = splu(matrix).solve
    P = np.zeros((n + 1, 2))
    P[u[k], :] = 1
    P[v[k], 0] = -1
    P[n, 1] = -1
    P = P[free]
    lift = solve(P)
    load = P.T @ lift
    assert np.linalg.eigvalsh(load).min() > 0
    return k, free, B, D, C, y, memory, solve, P, lift, load


def arms(last, total, force, m, r, load):
    """Implicit monotone momentum solve. Eliminate the shared approach analytically."""
    g = last.copy()
    for _ in range(20):
        q = g.sum(axis=1)
        # load is for a change from the original east-only through flow.
        v = g.copy()
        v[:, 0] -= total
        residual = (
            m[:, 1:] * (g - last)
            + r[:, 1:] * g * abs(g)
            + (m[:, 0] * (q - last.sum(axis=1)) + r[:, 0] * q * abs(q))[:, None]
            + np.einsum("nij,nj->ni", load, v)
            - force
        )
        err = float(np.max(abs(residual)))
        if err < 1e-11:
            return g, err
        jac = load + (m[:, 0] + 2 * r[:, 0] * abs(q))[:, None, None]
        jac[:, 0, 0] += m[:, 1] + 2 * r[:, 1] * abs(g[:, 0])
        jac[:, 1, 1] += m[:, 2] + 2 * r[:, 2] * abs(g[:, 1])
        g -= np.linalg.solve(jac, residual[..., None])[..., 0]
    raise ValueError("nonlinear flow failed to converge")


def simulate(x, q, stage, volume, difference, path):
    m, r, ratio = geometry(x, q, stage, volume, path)
    k, free, B, D, C, y, mem, solve, P, lift, Z = operator(x, path["west_fraction_30"])
    sep = np.array([s in ("ports", "west") for s in MODES])
    load = np.where(sep[:, None, None], Z[None, :, :], Z[0, 0])
    size = len(MODES)
    flows = np.zeros((B.shape[1], size))
    head = np.zeros((B.shape[0], size))
    g = 1 / np.sqrt(r[0, :, 1:])
    g *= q[0] / g.sum(axis=1, keepdims=True)
    maxerr = 0.0
    maxbal = 0.0
    branches = np.zeros((len(q), size, 2))
    branches[0] = g
    ticks = (len(q) - 1) // 3
    changes = np.empty((ticks, len(x["codes"]), size))
    levels = np.zeros((ticks, len(free), size))
    old_levels = np.zeros_like(levels)
    for i in range(1, len(q)):
        saved = mem[:, None] * flows
        passive = solve(C[:, None] * head - B @ saved)
        f = (P.T @ passive).T
        f[~sep, 1] = f[~sep, 0]
        f += 0.5 * m[i, 0, 1] * (q[i] - q[i - 1]) + 0.25 * r[i, 0, 1] * q[i] * abs(q[i])
        f[-1, 1] -= difference[i]
        g, err = arms(g, q[i], f, m[i], r[i], load)
        branches[i] = g
        delta = g.copy()
        delta[:, 0] -= q[i]
        delta[~sep, 0] += delta[~sep, 1]
        delta[~sep, 1] = 0
        h = passive - lift @ delta.T
        flows = saved + y[:, None] * (D @ h)
        check = C[:, None] * (h - head) + B @ flows + P @ delta.T
        maxbal = max(maxbal, float(abs(check).max()))
        maxerr = max(maxerr, err)
        if i % 3 == 0:
            tick = i // 3 - 1
            changes[tick] = flows[:-1]
            changes[tick, k] = delta.sum(axis=1)
            levels[tick, free] = h
            old_levels[tick, free] = head
        head = h
    assert maxerr < 1e-8 and maxbal < 1e-7 and abs(changes[:, :, 0]).max() < 1e-7
    return changes, levels, (levels - old_levels) / DT, branches, ratio, maxerr, maxbal
