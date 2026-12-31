"""Bounded pairwise mixing with a separate ledger for prescribed water volumes."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure

METHODS = ("net", "opposed", "net_limited", "opposed_limited")


def interval(p, start, stop):
    """Strip away forecast data access before giving the solver its inputs."""
    begin = 2 * start
    end = 2 * stop
    ensure(0 <= begin < end < len(p.V), "unsupported interval")
    return SimpleNamespace(
        L=p.o.left,
        R=p.o.right,
        V=p.V[begin : end + 1],
        Q=p.Q[begin : end + 1],
        counts=p.counts[begin:end],
        block=1800.0,
    )


def curvature(p):
    # Choose a quadratic water path with the same end volumes and constant
    # unresolved rate. Cap it where the derivative would reverse sign.
    q = p.Q[:, 0] - p.Q[:, 1]
    diff = 0.5 * p.block * np.diff(q, axis=0)
    n = p.V.shape[1]
    raw = np.stack(
        [np.bincount(p.L, v, minlength=n) - np.bincount(p.R, v, minlength=n) for v in diff]
    )
    maximum = abs(np.diff(p.V, axis=0))
    bounded = np.clip(raw, -maximum, maximum)
    limited = abs(raw) > maximum + 1.0e-10
    info = {
        "limited": int(limited.sum()),
        "total": int(limited.size),
        "max_unlimited_midpoint": float(np.max(abs(0.25 * raw / p.V[:-1]))),
        "max_used_midpoint": float(np.max(abs(0.25 * bounded / p.V[:-1]))),
    }
    return bounded, info


def directed(L, R, v, w, flow, dt, opposed):
    # flow[0] is L to R, flow[1] is R to L. Rates are nonnegative.
    gross = flow * dt
    if not opposed:
        net = gross[0] - gross[1]
        gross = np.stack((np.maximum(net, 0.0), np.maximum(-net, 0.0)))
    f, b = gross
    n = len(v)
    incoming = np.bincount(L, b, minlength=n) + np.bincount(R, f, minlength=n)
    outgoing = np.bincount(L, f, minlength=n) + np.bincount(R, b, minlength=n)
    cfl = float(np.max(incoming / w))
    ensure(cfl <= 0.6500000001, "unstable exchange")
    adjustment = w - v + outgoing - incoming
    return SimpleNamespace(
        left=L, right=R, incoming=incoming, f=f, b=b, adjustment=adjustment, cfl=cfl, v=v, w=w
    )


def limits(L, R, c):
    upper = c.copy()
    lower = c.copy()
    for a, b in ((L, R), (R, L)):
        np.maximum.at(upper, a, c[b])
        np.minimum.at(lower, a, c[b])
    return lower, upper


def correct(s, c, low, lower, upper):
    """Restore as much of centred transport as each pair can exchange safely."""
    L, R = s.left, s.right
    n = len(c)
    # Positive is added to the left and simultaneously removed at right.
    mass = 0.5 * (s.f + s.b) * (c[L] - c[R])
    plus = np.maximum(mass, 0.0)
    minus = np.maximum(-mass, 0.0)
    gain = np.bincount(L, plus, minlength=n) + np.bincount(R, minus, minlength=n)
    loss = np.bincount(L, minus, minlength=n) + np.bincount(R, plus, minlength=n)

    def ratio(distance, demand):
        available = s.w * np.maximum(distance, 0.0)
        return np.divide(available, demand, out=np.ones(n), where=demand > 0).clip(0.0, 1.0)

    inc = ratio(upper - low, gain)
    dec = ratio(low - lower, loss)
    alpha = np.where(mass >= 0, np.minimum(inc[L], dec[R]), np.minimum(dec[L], inc[R]))
    accepted = mass * alpha
    lift = np.bincount(L, accepted, minlength=n) - np.bincount(R, accepted, minlength=n)
    return low + lift / s.w, float(abs(accepted).sum()), float(abs(mass).sum())


def advance(s, c, limited):
    L, R = s.left, s.right
    difference = c[R] - c[L]
    incoming = np.bincount(L, s.b * difference, minlength=len(c)) - np.bincount(
        R, s.f * difference, minlength=len(c)
    )
    low = c + incoming / s.w
    incoming_min = float(np.min(low))
    incoming_max = float(np.max(low))
    scale = max(1.0, float(np.max(abs(c))))
    ensure(
        incoming_min >= np.min(c) - 1.0e-11 * scale and incoming_max <= np.max(c) + 1.0e-11 * scale,
        "upwind created an extremum",
    )
    if limited:
        lower, upper = limits(L, R, c)
        result, accepted, requested = correct(s, c, low, lower, upper)
        excess = max(np.max(result - upper), np.max(lower - result), 0.0)
        ensure(excess < 1.0e-11 * scale, "corrected field creates local extrema")
    else:
        result, accepted, requested, excess = low, 0.0, 0.0, 0.0
    return result, accepted, requested, float(excess)


def evolve(plan, initial, method, multiple=1, balanced=False):
    ensure(method in METHODS and multiple in (1, 2), "unknown integration choice")
    ensure(
        np.all(plan.V > 0) and np.all(plan.Q >= 0) and np.isfinite(initial).all(), "unusable field"
    )
    ensure(
        initial.ndim == 2
        and initial.shape[1] == len(plan.V[0])
        and plan.Q.shape == (len(plan.V), 2, len(plan.L)),
        "wrong shapes",
    )
    ensure(
        np.all((plan.L >= 0) & (plan.R < len(plan.V[0])) & (plan.L < plan.R)), "unordered contacts"
    )
    opposed = method.startswith("opposed")
    limited = method.endswith("limited")
    maximum = 0.0
    c = initial.copy()
    n = len(c)
    accepted = np.zeros(n)
    requested = np.zeros(n)
    change = np.zeros(n)
    unsigned = np.zeros(n)
    volume_in = np.zeros(c.shape[1])
    volume_abs = np.zeros(c.shape[1])
    movement, curve = curvature(plan) if balanced else (None, None)
    ledger = np.zeros(n)
    excess = np.zeros(n)
    total = np.sum(plan.V[0] * c, axis=1)
    size = np.sum(plan.V[0] * abs(c), axis=1)
    for k, base in enumerate(plan.counts):
        count = int(multiple * base)
        before = plan.V[k]
        for j in range(count):
            a = (j + 0.5) / count
            z = (j + 1) / count
            after = (1 - z) * plan.V[k] + z * plan.V[k + 1]
            if movement is not None:
                after += z * (1 - z) * movement[k]
            flow = (1 - a) * plan.Q[k] + a * plan.Q[k + 1]
            s = directed(plan.L, plan.R, before, after, flow, plan.block / count, opposed)
            maximum = max(maximum, s.cfl)
            delta = c * s.adjustment
            volume_in += s.adjustment
            volume_abs += abs(s.adjustment)
            change += delta.sum(axis=1)
            unsigned += abs(delta).sum(axis=1)
            for idx in range(n):
                c[idx], f, g, over = advance(s, c[idx], limited)
                accepted[idx] += f
                requested[idx] += g
                excess[idx] = max(excess[idx], over)
            before = after
        residual = np.sum(before * c, axis=1) - total - change
        ledger = np.maximum(ledger, abs(residual) / np.maximum(size + unsigned, 1.0))
        ensure(np.max(ledger) < 5.0e-12, "mass ledger mismatch")
    ensure(np.isfinite(c).all(), "invalid final concentration")
    checks = []
    for i in range(n):
        checks.append(
            {
                "initial": float(total[i]),
                "final": float(c[i] @ plan.V[-1]),
                "other": float(change[i]),
                "absolute_other": float(unsigned[i]),
                "max_relative_imbalance": float(ledger[i]),
                "applied_fraction": float(accepted[i] / requested[i]) if requested[i] > 0 else None,
                "maximum_local_extremum": float(excess[i]) if limited else None,
            }
        )
    summary = {"steps": int(plan.counts.sum() * multiple), "max_courant": maximum, "scalar": checks}
    summary["absolute_other_volume_m3"] = float(np.sum(volume_abs))
    if balanced:
        summary["curve"] = curve
    return SimpleNamespace(final=c, summary=summary, other_water=volume_in)
