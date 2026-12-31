"""Implicit two-current reach coupled to the full free-surface graph."""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from shear import coefficients, incidence, DT, G, KAPPA

OPTIONS = ("identity", "mouth", "blind", "junction", "bed")
SPLIT = (375, 376, 377, 378, 379, 380)


def resistance(net, ids, mode):
    """Match the original conductance for an unchanging applied head."""
    m, r, _, _ = coefficients(net)
    area, width, perimeter = (net[v][ids] for v in ("area", "width", "perimeter"))
    depth = area / width
    ustar = np.sqrt(G) * net["n"][ids] * (area / perimeter)**(-1/6) * net["abs_flow"][ids] / area
    nu = KAPPA * ustar * depth / 6.
    mix = 4 * m[ids] * nu * DT / depth**2
    wall = .5 * np.maximum(0., 1 - width / perimeter)
    if mode == "identity":
        wall[:] = .5
    if mode == "bed":
        wall[:] = 0.
    assert np.all(mix > 0.) and np.all(r[ids] > 0.)
    drag = mix[:, None, None] * np.array([[1., -1.], [-1., 1.]])
    drag[:, 0, 0] += 4 * r[ids] * wall
    drag[:, 1, 1] += 4 * r[ids] * (1 - wall)
    drag *= (r[ids] * np.linalg.inv(drag).sum(axis=(1, 2)))[:, None, None]
    assert np.linalg.eigvalsh(drag).min() > 0
    np.testing.assert_allclose(np.linalg.inv(drag).sum(axis=(1, 2)) * r[ids], 1., atol=1.e-11)
    return drag


def advance(net, q, picks, mode):
    assert mode in OPTIONS and (len(q) - 1) % 3 == 0
    B, mass, free, cap = incidence(net)
    m, r, _, _ = coefficients(net)
    ids = np.array([list(net["codes"]).index(c) for c in SPLIT])
    constrained = mode in ("identity", "junction", "bed")
    if mode == "mouth":
        ids = ids[3:4]
    if mode == "blind":
        ids = ids[:4]
    other = np.ones(len(m), dtype=bool)
    other[ids] = False
    P, U = B[:, ids], B[:, other]
    UT = U.T.tocsr()
    inside = net["end"][ids[:4]] if constrained else np.array([], dtype=int)
    assert free[inside].all()
    C = P[np.searchsorted(np.flatnonzero(free), inside)]
    # The first rows impose continuity of total flow, the last continuity of
    # upper minus lower flow, leaving one half of storage in each layer.
    together = sparse.kron(sparse.eye(len(ids)), [[1., 1.]])
    difference = sparse.kron(sparse.eye(len(ids)), [[1., -1.]])
    mapping = sparse.vstack([P @ together, C @ difference], format="csr")
    pressure = mapping.T.tocsr()
    blocks = resistance(net, ids, mode)
    M = np.repeat(2*m[ids], 2)
    drag = sparse.block_diag([sparse.csr_matrix(v) for v in blocks], format="csr")
    inverse = np.linalg.inv(blocks + 2*m[ids, None, None]*np.eye(2))
    A = sparse.block_diag([sparse.csr_matrix(v) for v in inverse], format="csr")
    a = 1. / (m[other]+r[other])
    H = sparse.diags(mass) + U @ sparse.diags(a) @ UT
    zeros = sparse.csr_matrix((len(inside), len(inside)))
    solve = splu((sparse.block_diag([H, zeros]) + mapping @ A @ pressure).tocsc()).solve
    old = np.zeros(len(mass))
    h, dh = np.zeros(len(free)), np.zeros(len(free))
    flow = np.zeros(len(m))
    x = np.repeat(q[0, ids]/2, 2)
    first = .5 * (M*x) @ x
    work = loss = time_loss = continuity = shear = head = 0.
    out = np.empty(((len(q) - 1)//3, len(picks), 2))
    start, end = net["start"][picks], net["end"][picks]
    history = np.empty((len(q) - 1, 2))
    elk = list(net["codes"][ids]).index(378)
    rhs = np.zeros(len(mass)+len(inside))
    for i in range(1, len(q)):
        base = q[i, ids]
        reference = m[ids]*(base - q[i-1, ids]) + r[ids]*base
        carried = np.repeat(reference, 2)
        y = A @ (M*x + carried)
        memory = a*m[other]*flow[other]
        rhs[:len(mass)] = mass*old - U @ memory + P @ base
        z = solve(rhs - mapping @ y)
        level = z[:len(mass)]
        gradient = pressure @ z
        now = y + A @ gradient
        correction = np.empty_like(flow)
        drop = UT @ level
        correction[other] = memory + a*drop
        correction[ids] = now.reshape(-1, 2).sum(axis=1) - base
        continuity = max(continuity, abs(mass*(level-old) + B @ correction).max())
        if constrained:
            shear = max(shear, abs(C @ (now[::2]-now[1::2])).max())
        accel = m[other]*(correction[other]-flow[other]) + r[other]*correction[other] - drop
        stress = drag @ now
        step = now - x
        force = carried + gradient
        head = max(head, abs(accel).max(initial=0.), abs(M*step + stress - force).max())
        work += now @ force
        loss += now @ stress
        time_loss += .5*(M*step) @ step
        history[i-1] = now[2*elk:2*elk+2]
        if i % 3 == 0:
            h[free], dh[free] = level, level-old
            out[i//3-1, :, 0] = correction[picks] + .5*cap[picks]/DT*(dh[start]-dh[end])
            out[i//3-1, :, 1] = .5*(h[start]+h[end])
        x, flow, old = now, correction, level
    change = .5*(M*x) @ x - first
    error = abs(work - loss - time_loss - change) / max(1., abs(work), loss, abs(change))
    assert loss >= 0 and error < 1.e-8
    assert max(continuity, shear) < 1.e-7 and head < 1.e-8
    if mode == "identity":
        assert abs(out).max() < 1.e-8
    total = history.sum(axis=1)
    upper, lower = history.T
    counts = {}
    for name, sign in (("ebb", 1), ("flood", -1)):
        mask = sign*total > 1.e-8
        counts[name] = dict(steps=int(mask.sum()),
                            surface_against=int((mask & (sign*upper < -1.e-8)).sum()),
                            bed_against=int((mask & (sign*lower < -1.e-8)).sum()))
    counts["peak_exchange"] = .5*(abs(history).sum(axis=1) - abs(total)).max()
    return out, dict(node=continuity, internal=shear, pressure=head, work=work, resistance=loss,
                     implicit_damping=time_loss, end_minus_start=change, balance=error, elk=counts,
                     max_abs_change=abs(out).max(axis=(0, 1)).tolist())
