"""Series and parallel reduction of a passive cross-channel momentum model."""
import numpy as np
from scipy.sparse import diags
from scipy.sparse.linalg import splu
from shear import coefficients, incidence, DT

OPTIONS = ("identity", "mix", "parallel", "outside")
SITES = ("SUT", "SSS", "GES")


def geometry(reach, mode):
    """Unit-free path lengths, wet area and conveyance relative to one section."""
    if mode not in OPTIONS:
        raise ValueError(mode)
    rows = []
    orientation = 1
    assert len(reach["transects"]) == len(reach["k_m_inv"]) == 20
    for r, k in zip(reach["transects"], reach["k_m_inv"]):
        if mode == "identity" or not r or r["coverage"] < .8:
            rows.append(np.ones((3, 2)) * 3.)
            continue
        if abs(k) > 1.e-8:
            orientation = 1 if k > 0 else -1
        # The referenced survey samples negative distances on the right bank.
        length = 1. - k * r["width"] * np.arange(-1, 2) / 3.
        area, conveyance = np.asarray(r["area"]), np.asarray(r["conveyance"])
        if np.any(length <= 0) or np.any(area <= 0) or np.any(conveyance <= 0):
            raise ValueError("Unresolved third")
        np.testing.assert_allclose([area.sum(), conveyance.sum()], 1.)
        values = np.column_stack([length / area, length / conveyance])
        rows.append(values[::-1] if mode == "outside" and orientation < 0 else values)
    result = np.array(rows)
    if mode in ("parallel", "outside"):
        result = np.mean(result, axis=0, keepdims=True)
    raw_mass, raw_drag = result.transpose(2, 0, 1)
    # Each section contributes 1/N of the original steady head drop.
    ratio = (1 / raw_drag).sum(axis=1, keepdims=True)
    return raw_mass / len(result), raw_drag * ratio / len(result)


def paths(m, r, q0, survey, mode, names=SITES):
    branches = [geometry(survey[k]["reach"], mode) for k in names]
    mm = m[:, None, None] * np.stack([a for a, _ in branches])
    rr = r[:, None, None] * np.stack([b for _, b in branches])
    assert np.min(rr) > 0 and np.min(mm) > 0
    resistance = 1. / (1. / rr).sum(axis=2)
    np.testing.assert_allclose(resistance.sum(axis=1), r)
    initial = q0[:, None, None] * resistance[:, :, None] / rr
    return mm, rr, initial


def advance(net, q, picks, special, survey, mode, names=SITES, fractions=None):
    """Retain the full network storage and solve for pressure and branch flows together."""
    B, mass, free, cap = incidence(net)
    D = B.T.tocsr()
    m, r, _, _ = coefficients(net)
    m0, r0 = m[special], r[special]
    mm, rr, paths_old = paths(m0, r0, q[0, special], survey, mode, names)
    if fractions is not None:
        assert len(fractions) == len(picks) and np.all((fractions >= 0.) & (fractions <= 1.))
    conductance = 1. / (mm + rr)
    # Effective head per unit through-flow at each section and over the reach.
    cost = 1. / conductance.sum(axis=2)
    total_cost = cost.sum(axis=1)
    admit = 1. / (m + r)
    admit[special] = 1. / total_cost
    solve = splu((B @ diags(admit) @ D + diags(mass)).tocsc()).solve
    level = np.zeros(len(free))
    flow = np.zeros(len(m))
    kin0 = .5 * np.sum(mm * paths_old**2)
    work = friction = damping = 0.
    node_error = head_error = strip_error = peak_m = 0.
    out = np.empty(((len(q) - 1) // 3, len(picks), 2))
    start, end = net["start"][picks], net["end"][picks]
    for i in range(1, len(q)):
        old = level[free]
        base = q[i, special]
        reference = m0 * (base - q[i-1, special]) + r0 * base
        memory = conductance * mm * paths_old
        carried = memory.sum(axis=2)
        rhs = m * flow
        rhs[special] = reference + (cost * carried).sum(axis=1) - total_cost * base
        head = solve(mass * old - B @ (admit * rhs))
        drop = D @ head
        new = admit * (rhs + drop)
        target = base + new[special]
        pressure = cost * (target[:, None] - carried)
        currents = conductance * pressure[:, :, None] + memory
        step = currents - paths_old
        force = mm * step + rr * currents
        momentum = m * (new - flow) + r * new - drop
        momentum[special] = pressure.sum(axis=1) - reference - drop[special]
        node_error = max(node_error, abs(mass * (head - old) + B @ new).max())
        head_error = max(head_error, abs(momentum).max(), abs(force - pressure[:, :, None]).max())
        strip_error = max(strip_error, abs(currents.sum(axis=2) - target[:, None]).max())
        peak_m = max(peak_m, abs(head).max())
        # Quantities are in head times flow. One common multiplier converts to energy.
        work += pressure.sum(axis=1) @ target
        friction += np.sum(rr * currents**2)
        damping += .5 * np.sum(mm * step**2)
        if i % 3 == 0:
            diff = np.zeros_like(level)
            diff[free] = head - old
            if fractions is None:
                out[i // 3 - 1, :, 0] = new[picks] + .5 * cap[picks] / DT * (diff[start] - diff[end])
            else:
                change = (1 - fractions) * diff[start] - fractions * diff[end]
                out[i // 3 - 1, :, 0] = new[picks] + cap[picks] / DT * change
        paths_old, flow = currents, new
        level[free] = head
        if i % 3 == 0:
            if fractions is None:
                out[i // 3 - 1, :, 1] = .5 * (level[start] + level[end])
            else:
                out[i // 3 - 1, :, 1] = (1 - fractions) * level[start] + fractions * level[end]
    kin = .5 * np.sum(mm * paths_old**2) - kin0
    balance = abs(work - friction - damping - kin) / max(1., abs(work), friction, abs(kin))
    assert np.isfinite(out).all() and balance < 1.e-8 and min(friction, damping) >= 0
    assert node_error < 1.e-7 and head_error < 1.e-8 and strip_error < 1.e-7
    if mode == "identity":
        assert abs(out).max() < 1.e-8
    factor = 9.80665 * DT * 1000 / 1.e9
    return out, dict(momentum_m=float(head_error), nodes_m3s=float(node_error), paths_m3s=float(strip_error),
                     work_GJ=float(work*factor), friction_GJ=float(friction*factor),
                     kinetic_GJ=float(kin*factor), damping_GJ=float(damping*factor),
                     work_residual=float(balance), peak_head_m=float(peak_m),
                     steady_drag_check="unchanged", step_cost_ratio=(total_cost / (m0 + r0)).tolist())
