"""Recover individually bounded layer flows while locking their depth mean."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from bounds import shape, traces
from dual import flux, recover


def make_limits(t, h, vel, sigma):
    count = len(sigma)
    n = t.shared.sum()
    arrays = {k: np.empty((count, n)) for k in ("raw", "lo", "hi", "mean")}
    agree = np.empty((count, n), bool)
    for layer, u in enumerate(vel):
        base = recover(t, h, u, "linear")
        tr = traces(t, h, u)
        arrays["raw"][layer] = base.r[tr.i]
        for k in ["lo", "hi", "mean"]:
            arrays[k][layer] = getattr(tr, k)
        agree[layer] = tr.agreed
    u0 = np.einsum("l,lti->ti", sigma, vel)
    bulk = recover(t, h, u0, "linear")
    tr = traces(t, h, u0)
    bounded, _ = shape(t, bulk, tr, "limiter")
    ensure(abs(sigma @ arrays["raw"] - bulk.r[tr.i]).max() < 1e-6, "nonadditive source")
    return SimpleNamespace(**arrays, agree=agree, tr=tr, bulk=bulk, bounded=bounded, sigma=sigma)


def rewritten(t, q, tr, value):
    delta = value - q.r[tr.i]
    d = np.zeros_like(q.r)
    e = np.zeros_like(q.r)
    d[tr.i] = delta
    e[t.next_star[tr.i]] = -delta
    moved = d + e
    total = q.target + moved
    # Test after writing the transferred values. A native vertex sees no
    # change to its summed divergence, including boundary path endpoints.
    right = q.r + d
    left = q.left + e
    diagonal = 0.5 * total - right - q.median
    error = float(abs(np.bincount(t.node, total - q.target)).max())
    ensure(
        error < 1e-6 and np.max(abs(left - q.median[t.prev] - diagonal - 0.5 * total)) < 1e-6,
        "adjustment changes the native volume budget",
    )
    return SimpleNamespace(r=right, left=left, j=diagonal, target=total, error=error)


def project(raw, lo, hi, target, sigma):
    """Nearest layer transports in thickness norm with fixed weighted sum."""
    ensure(np.all(sigma > 0) and abs(sigma.sum() - 1) < 1e-12, "layer thicknesses")
    ensure(np.all(lo <= hi), "inverted limits")
    ensure(
        np.all(target >= sigma @ lo - 1e-7) and np.all(target <= sigma @ hi + 1e-7),
        "infeasible total",
    )
    q = raw + (target - sigma @ raw)
    mask = np.any((q < lo) | (q > hi), axis=0)
    if mask.any():
        x = raw[:, mask]
        a = lo[:, mask]
        b = hi[:, mask]
        bottom = (a - x).min(0)
        top = (b - x).max(0)
        area = target[mask]
        for _ in range(64):
            mid = (bottom + top) * 0.5
            above = sigma @ np.clip(x + mid, a, b) > area
            top = np.where(above, mid, top)
            bottom = np.where(above, bottom, mid)
        q[:, mask] = np.clip(x + (bottom + top) * 0.5, a, b)
    ensure(np.max(abs(sigma @ q - target)) < 1e-6, "layer closure")
    return q


def variants(x):
    i = x.tr.i
    wanted = x.bounded.r[i]
    raw = x.bulk.r[i]
    yield "layerwise", np.clip(x.raw, x.lo, x.hi), wanted
    yield "uniform", x.raw + (wanted - raw), wanted
    changed = abs(wanted - raw) > 1e-12
    ratio = np.divide(wanted - raw, x.tr.mean - raw, out=np.zeros_like(raw), where=changed)
    ensure(np.all((ratio >= 0) & (ratio <= 1)), "invalid frozen coefficient")
    yield "frozen", x.raw + ratio * (x.mean - x.raw), wanted
    a = x.sigma @ x.lo
    b = x.sigma @ x.hi
    feasible = (wanted >= a - 1e-7) & (wanted <= b + 1e-7)
    if feasible.all():
        yield "joint", project(x.raw, x.lo, x.hi, wanted, x.sigma), wanted
    if np.all((x.tr.lo <= b + 1e-7) & (x.tr.hi >= a - 1e-7)):
        common = np.clip(wanted, np.maximum(x.tr.lo, a), np.minimum(x.tr.hi, b))
        ensure(np.all((common >= x.tr.lo - 1e-7) & (common <= x.tr.hi + 1e-7)), "bulk conflict")
        yield "adjusted", project(x.raw, x.lo, x.hi, common, x.sigma), common


def cap_report(x):
    wanted = x.bounded.r[x.tr.i]
    a = x.sigma @ x.lo
    b = x.sigma @ x.hi
    gap = abs(np.clip(wanted, a, b) - wanted)
    return {
        "edges": len(wanted),
        "fixed_infeasible": int(np.sum(gap > 1e-7)),
        "max_m3_s": float(gap.max()),
        "max_m_s": float((gap / x.tr.area).max()),
        "disjoint": int(np.sum((x.tr.lo > b + 1e-7) | (x.tr.hi < a - 1e-7))),
    }


def layer_section(t, q, p):
    i = p.piece.sector
    return (
        p.primary * np.where(p.piece.positive, q.r[i], q.left[i])
        + p.diagonal * q.j[i]
        + p.d * q.target[i]
    )


def evaluate(t, h, vel, x, op, p, q, target, reference, o, area):
    active = 0
    all_full = []
    gate = []
    error = 0.0
    for layer, u in enumerate(vel):
        item = rewritten(t, recover(t, h, u, "linear"), x.tr, q[layer])
        error = max(item.error, error)
        all_full.append(flux(op, item))
        gate.append(layer_section(t, item, p))
    full = np.stack(all_full)
    profile = np.stack(gate)
    desired = rewritten(t, x.bulk, x.tr, target)
    change = x.sigma @ full - flux(op, desired)
    # Compare the adjusted target with the original fixed mean separately.
    original = x.sigma @ full - flux(op, x.bounded)
    sections = np.array([profile[:, p.piece.edge == e].sum(1) for e in np.flatnonzero(o.gate)]).T
    ensure(
        np.max(abs(sections - full[:, o.gate] * o.sign[o.gate])) < 1e-6, "subsection disagreement"
    )
    opposite = x.agree & (q * x.mean < 0)
    blocked = opposite & (abs(q) > 0.10 * x.tr.area)
    paired = full * reference < 0
    active = paired & (abs(reference) > 0.10 * area) & (abs(full) > 0.10 * area)
    support = (o.degree == 2) & o.covered
    return profile, {
        "dual_budget_error_m3_s": error,
        "imposed_mean_error_m3_s": float(abs(change).max()),
        "original_mean_difference_m3_s": float(abs(original).max()),
        "gate_original_error_m3_s": float(abs(original[o.gate]).max()),
        "max_locked_primal_error_m3_s": float(np.max(abs(x.sigma @ q - target))),
        "violation": int(np.sum((q < x.lo - 1e-7) | (q > x.hi + 1e-7))),
        "paired_fine": int(x.agree.sum()),
        "paired_fine_reversals": int(blocked.sum()),
        "paired_fine_slack": int(np.sum(opposite & ~blocked)),
        "coarse_samples": int(np.sum(support) * len(full)),
        "coarse_reversals": int(np.sum(active[:, support])),
        "coarse_slack": int(np.sum((paired & ~active)[:, support])),
        "gate_reversals": int(np.sum(active[:, o.gate])),
    }
