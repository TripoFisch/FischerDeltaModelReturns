"""Isolate the water that a bounded, fully mixed side store could return."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from march_inputs import BLOCK, MAX_CFL
from transport_steps import advance, directed

METHODS = ("local", "fixed", "bank", "half", "full")


def clock(s):
    """Include external supply as well as all ordinary incoming water."""
    L, R = s.o.left, s.o.right
    vol = s.V
    size = vol.shape[1]
    high = np.maximum(s.Q[1:], s.Q[:-1])
    bound = []
    for weights, change in zip(high, np.diff(vol, axis=0)):
        inflow = np.bincount(R, weights[0], minlength=size) + np.bincount(
            L, weights[1], minlength=size
        )
        outflow = np.bincount(L, weights[0], minlength=size) + np.bincount(
            R, weights[1], minlength=size
        )
        # qin + max(dV + qout - qin, 0) = max(qin, dV + qout).
        bound.append(np.maximum(inflow * BLOCK, outflow * BLOCK + change))
    ratio = np.array(bound) / np.minimum(vol[:-1], vol[1:])
    steps = np.maximum(1, np.ceil(ratio.max(1) / MAX_CFL).astype(np.int64))
    ensure(np.all(steps >= s.counts), "lost original clock")
    return steps


def capacity(plan, edge, method):
    ensure(method in METHODS, "unexpected storage treatment")
    prism = np.ptp(plan.V, axis=0)
    if method == "bank":
        return np.where(edge, prism, 0.0)
    if method == "half":
        return 0.5 * prism
    if method == "full":
        return prism
    return np.zeros_like(prism)


def displace(storage, cap, add, draw):
    """Water moves either to or from the local volume, never both at once."""
    take = np.minimum(draw, storage)
    keep = np.minimum(add, np.maximum(0.0, cap - storage))
    final = storage - take + keep
    return take, keep, final


def blank(f, cap):
    return SimpleNamespace(
        water=np.zeros_like(cap),
        field=f.copy(),
        cap=cap,
        active=f.copy(),
        source=np.zeros_like(cap),
        sink=np.zeros_like(cap),
        back=np.zeros_like(cap),
        gained=np.zeros_like(cap),
        change=np.zeros(len(f)),
        exposure=np.zeros(len(f)),
        residual=np.zeros(len(f)),
        violation=np.zeros(len(f)),
    )


def exchange(state, s, inward, outward, fixed):
    take, keep, final = displace(state.water, state.cap, outward, inward)
    supply = inward - take
    loss = outward - keep
    share = np.divide(keep, final, out=np.zeros_like(keep), where=final > 0.0)
    for i, c in enumerate(state.active):
        store = state.field[i]
        source = c if fixed is None else fixed[i]
        # Horizontal and layer exchanges first, with all terms evaluated at
        # the beginning of the step. Both water stores are perfectly mixed.
        low, _, _, _ = advance(s, c, False)
        extra = take * (store - c)
        if fixed is not None:
            extra += supply * (source - c)
        amount = supply * source
        released = loss * c
        state.change[i] += amount.sum() - released.sum()
        state.exposure[i] += abs(amount).sum() + abs(released).sum()
        store += share * (c - store)
        c[:] = low + extra / s.w
    state.water = final
    state.source += supply
    state.sink += loss
    state.back += take
    state.gained += keep


def integrate(plan, initial, edge, methods=METHODS):
    ensure(initial.ndim == 2 and initial.shape[1] == len(plan.V[0]), "property shape")
    ensure(np.all(plan.V > 0) and np.all(plan.Q >= 0) and np.isfinite(initial).all(), "water field")
    ensure(edge.shape == initial.shape[1:] and edge.dtype == bool, "edge shape")
    ensure(methods and set(methods) <= set(METHODS), "unknown trial")
    states = {key: blank(initial, capacity(plan, edge, key)) for key in methods}
    original = initial @ plan.V[0]
    scale = abs(initial) @ plan.V[0]
    lo = initial.min(axis=1)
    hi = initial.max(axis=1)
    adjust_in = np.zeros_like(plan.V[0])
    adjust_out = adjust_in.copy()
    largest = 0.0
    for k, count in enumerate(plan.counts):
        v = plan.V[k]
        for j in range(count):
            time = (j + 0.5) / count
            b = (j + 1) / count
            w = (1 - b) * plan.V[k] + b * plan.V[k + 1]
            q = (1 - time) * plan.Q[k] + time * plan.Q[k + 1]
            s = directed(plan.L, plan.R, v, w, q, plan.block / count, False)
            supply = np.maximum(s.adjustment, 0.0)
            loss = np.maximum(-s.adjustment, 0.0)
            largest = max(largest, float(np.max((s.incoming + supply) / w)))
            ensure(largest <= MAX_CFL + 1e-10, "unstable external exchange")
            adjust_in += supply
            adjust_out += loss
            for key, item in states.items():
                exchange(item, s, supply, loss, initial if key == "fixed" else None)
                high = np.maximum(item.active.max(axis=1), item.field.max(axis=1))
                low = np.minimum(item.active.min(axis=1), item.field.min(axis=1))
                item.violation = np.maximum(item.violation, np.maximum(high - hi, lo - low))
                ensure(np.all(item.violation < 1e-9), "created global extreme")
                ensure(
                    np.min(item.water) >= 0 and np.max(item.water - item.cap) <= 1.0e-7,
                    "store capacity",
                )
            v = w
        for item in states.values():
            total = item.active @ w + item.field @ item.water
            diff = abs(total - original - item.change) / np.maximum(1.0, scale + item.exposure)
            item.residual = np.maximum(diff, item.residual)
            ensure(np.max(item.residual) < 5e-12, "combined tracer mass")
    for state in states.values():
        close = np.stack(
            [
                state.source + state.back - adjust_in,
                state.sink + state.gained - adjust_out,
                state.gained - state.back - state.water,
            ]
        )
        state.water_error = float(np.max(abs(close) / plan.V[0]))
        ensure(state.water_error < 1e-9, "store accounting")
        state.summary = {
            "steps": int(plan.counts.sum()),
            "max_fraction": largest,
            "water_relative": state.water_error,
            "scalar": [
                {
                    "initial": float(original[i]),
                    "final": float(state.active[i] @ w),
                    "remaining": float(state.field[i] @ state.water),
                    "external": float(state.change[i]),
                    "absolute_external": float(state.exposure[i]),
                    "max_imbalance": float(state.residual[i]),
                    "extreme": float(state.violation[i]),
                }
                for i in range(len(initial))
            ],
        }
    return SimpleNamespace(states=states, supply=adjust_in, loss=adjust_out)
