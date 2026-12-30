"""Passive memory of a vertical velocity profile on a linearized tidal graph."""
import numpy as np
from scipy.sparse import csc_matrix, diags
from scipy.sparse.linalg import splu

G = 9.80665
DT = 300.0
KAPPA = 0.4


def coefficients(net):
    length, area, width = (net[k] for k in ("length", "area", "width"))
    radius = area / net["perimeter"]
    depth = area / width
    friction_ratio = np.sqrt(G) * net["n"] * radius ** (-1 / 6)
    # The logarithm of fractional height has unit variance on (0,1).
    shape = (friction_ratio / KAPPA) ** 2
    ustar = friction_ratio * net["abs_flow"] / area
    rate = np.pi**2 * KAPPA * ustar / (6 * depth)
    inertia = length / (G * DT * area)
    drag = 2 * net["abs_flow"] * length * net["n"] ** 2 / (area**2 * radius ** (4 / 3))
    assert np.all(inertia > 0) and np.all(rate >= 0) and np.all(drag >= 0)
    return inertia, drag, shape, rate * DT / (1 + rate * DT)


def incidence(net):
    u, v = net["start"], net["end"]
    n = len(net["boundary"])
    j = np.arange(len(u))
    B = csc_matrix((np.r_[np.ones(len(u)), -np.ones(len(v))],
                    (np.r_[u, v], np.r_[j, j])), shape=(n, len(u)))
    cap = 0.5 * net["length"] * net["width"]
    mass = abs(B) @ cap / DT
    free = ~net["boundary"].astype(bool) & (mass > 0)
    return B[free].tocsr(), mass[free], free, cap


def advance(net, q, picks, shape, weight):
    """All perturbations start at zero. Return only the gauge projections."""
    B, mass, free, cap = incidence(net)
    D = B.T.tocsr()
    m, r, _, _ = coefficients(net)
    extra = m * shape
    admittance = 1 / (m + r + extra * weight)
    solve = splu((B @ diags(admittance) @ D + diags(mass)).tocsc()).solve
    level = np.zeros_like(free, dtype=float)
    flow = np.zeros(len(m))
    p = q[0].copy()
    balance = momentum = work = lost = peak = 0.
    outputs = np.empty(((len(q) - 1) // 3, len(picks), 2))
    start, end = net["start"][picks], net["end"][picks]
    areas = cap[picks] / DT
    for i in range(1, len(q)):
        old = level[free]
        saved = admittance * (m * flow - extra * weight * (q[i] - p))
        head = solve(mass * old - B @ saved)
        drop = D @ head
        new = saved + admittance * drop
        total = q[i] + new
        difference = total - p
        dp = weight * difference
        shear = extra * dp
        balance = max(balance, float(np.max(abs(mass * (head - old) + B @ new))))
        error = m * (new - flow) + r * new + shear - drop
        momentum = max(momentum, float(np.max(abs(error))))
        peak = max(peak, float(np.max(abs(head))))
        work += shear @ total
        lost += shear @ (difference - dp * 0.5)
        p += dp
        flow = new
        if i % 3 == 0:
            change = np.zeros_like(level)
            change[free] = head - old
            slot = outputs[i // 3 - 1]
            slot[:, 0] = new[picks]
            # The gauge sees both the through-flow and the endpoint storage.
            slot[:, 0] += areas * ((1 - net["fractions"]) * change[start] - net["fractions"] * change[end])
        level[free] = head
        if i % 3 == 0:
            slot[:, 1] = (1 - net["fractions"]) * level[start] + net["fractions"] * level[end]
    stored = 0.5 * extra @ ((p - q[0]) * (p + q[0]))
    closure = float(abs(work - stored - lost) / max(1., abs(work), abs(stored), abs(lost)))
    assert lost >= 0 and closure < 1e-9 and balance < 1e-7 and momentum < 1e-8
    assert np.isfinite(outputs).all()
    factor = DT * G * 1000 / 1e9
    return outputs, dict(continuity=balance, momentum=momentum, peak_m=peak, work_GJ=float(work * factor),
                         loss_GJ=float(lost * factor), stored_change_GJ=float(stored * factor), closure=closure)
