"""Move the unheated water and a separate signed surface heat increment."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from exchange_kernel import ALL, LIGHT, implicit, return_to_middle
from surface import WATER_RHO_CP
from transport_steps import advance, directed

TERMS = (
    "horizontal",
    "vertical",
    "absolute_vertical",
    "external",
    "direct",
    "diffusive",
    "absolute_diffusive",
    "return",
    "gross_return",
    "uphill",
    "uphill_increment",
    "beyond_equal",
)


def bed_links(plan, n):
    bottom = plan.L >= 3 * n
    vertical = (plan.R >= 3 * n) & ~bottom
    ensure(
        np.array_equal(plan.L[vertical], 2 * n + np.arange(n))
        and np.array_equal(plan.R[vertical], 3 * n + np.arange(n)),
        "unexpected bottom links",
    )
    horizontal = np.flatnonzero(bottom)
    return SimpleNamespace(
        join=np.flatnonzero(vertical),
        edge=horizontal,
        left=plan.L[horizontal] - 3 * n,
        right=plan.R[horizontal] - 3 * n,
    )


def motion(state, pairs, old, added, terms):
    n = old.shape[1]
    x = state.f[pairs.join] * old[-2] - state.b[pairs.join] * old[-1]
    y = state.f[pairs.edge] * old[-1, pairs.left] - state.b[pairs.edge] * old[-1, pairs.right]
    terms["horizontal"] += np.bincount(pairs.right, y, minlength=n) - np.bincount(
        pairs.left, y, minlength=n
    )
    terms["vertical"] += x
    terms["absolute_vertical"] += abs(x)
    terms["external"] += added[-n:]


def integrate(plan, initial, sigma, area, net, sun, conductance, solar):
    n = len(area)
    variants = LIGHT if solar else ALL
    slots = ("salt", "unheated", *variants)
    ensure(
        len(sigma) == 4 and len(sun) == len(plan.counts) + 1 and initial.shape == (2, 4 * n),
        "wrong fields",
    )
    ensure(np.all(sigma > 0) and abs(sigma.sum() - 1) < 1e-12 and np.all(area > 0.0), "geometry")
    pairs = bed_links(plan, n)
    values = np.zeros((len(slots), 4 * n))
    values[:2] = initial
    start = values @ plan.V[0]
    volume_scale = abs(values) @ plan.V[0]
    charge = np.zeros(len(slots))
    unmatched = np.zeros(len(slots))
    budget = np.zeros(len(slots))
    base = np.zeros(n)
    absolute = np.zeros(n)
    term = {name: {field: np.zeros(n) for field in TERMS} for name in variants}
    matrix_error = 0.0
    excess = 0.0
    peak = 0.0
    for k, count in enumerate(plan.counts):
        dt = plan.block / count
        v = plan.V[k]
        rate = net + 0.5 * (sun[k] + sun[k + 1]) if solar else net
        amount = rate * area * dt / WATER_RHO_CP
        base += amount * count
        absolute += abs(amount) * count
        charge[2:] += amount.sum() * count
        volume_scale[2:] += abs(amount).sum() * count
        for j in range(count):
            m = (j + 0.5) / count
            b = (j + 1) / count
            w = (1.0 - b) * plan.V[k] + b * plan.V[k + 1]
            out = w.reshape(4, n)
            q = (1.0 - m) * plan.Q[k] + m * plan.Q[k + 1]
            state = directed(plan.L, plan.R, v, w, q, dt, False)
            peak = max(peak, state.cfl)
            source = values * state.adjustment
            unmatched += source.sum(1)
            volume_scale += abs(source).sum(1)
            for idx, name in enumerate(slots):
                tracer = values[idx]
                if idx >= 2:
                    motion(state, pairs, tracer.reshape(4, n), source[idx], term[name])
                tracer[:], _, _, _ = advance(state, tracer, False)
                if idx < 2:
                    continue
                local = tracer.reshape(4, n)
                if name == "mixed":
                    local += sigma[:, None] * amount / out
                    term[name]["direct"] += sigma[-1] * amount
                else:
                    local[0] += amount / out[0]
                if name not in ("surface", "mixed", "locked_surface"):
                    arm = {"diffusion": 0, "wind": 1, "contact": 2, "locked_diffusion": 0}[name]
                    updated, flux, imbalance, high = implicit(local, out, conductance[k, arm])
                    matrix_error = max(matrix_error, imbalance)
                    excess = max(excess, high)
                    local[:] = updated
                    term[name]["diffusive"] += flux
                    term[name]["absolute_diffusive"] += abs(flux)
                if name.startswith("locked_"):
                    transfer, wrong, anomaly, crossing = return_to_middle(
                        local, out, values[1].reshape(4, n)
                    )
                    t = term[name]
                    t["return"] += transfer
                    t["gross_return"] += abs(transfer)
                    t["uphill"] += wrong
                    t["uphill_increment"] += anomaly
                    t["beyond_equal"] += crossing
            v = w
        delta = values @ v - start - charge - unmatched
        budget = np.maximum(budget, abs(delta) / np.maximum(volume_scale, 1.0))
        ensure(np.max(budget) < 5.0e-11, "energy ledger imbalance")
    ensure(np.isfinite(values).all(), "invalid tracer state")
    closures = {}
    for idx, name in enumerate(slots):
        final = float(values[idx] @ w)
        closures[name] = {
            "initial": float(start[idx]),
            "source": float(charge[idx]),
            "other": float(unmatched[idx]),
            "ending": final,
            "scale": float(volume_scale[idx]),
            "maximum": float(budget[idx]),
        }
        if idx < 2:
            continue
        t = term[name]
        t["ending"] = values[idx, -n:] * w[-n:]
        t["signed_input"] = base
        t["absolute_input"] = absolute
        discrepancy = (
            t["horizontal"]
            + t["vertical"]
            + t["external"]
            + t["direct"]
            + t["diffusive"]
            - t["return"]
            - t["ending"]
        )
        scale = (
            absolute
            + t["absolute_vertical"]
            + t["absolute_diffusive"]
            + t["gross_return"]
            + abs(t["horizontal"])
        )
        error = float(np.max(abs(discrepancy) / np.maximum(1.0, scale)))
        ensure(error < 1e-8, "individual bottom budget")
        closures[name]["bottom_relative"] = error
    return SimpleNamespace(
        values=values,
        keys=slots,
        terms=term,
        ledger=closures,
        maximum=peak,
        excess=excess,
        matrix_error=matrix_error,
        steps=int(sum(plan.counts)),
    )
