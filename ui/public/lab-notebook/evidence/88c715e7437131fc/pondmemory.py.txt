"""Estimate missing pool heat from pre-issue atmospheric and outflow histories."""

import json
from pathlib import Path

import numpy as np
import pondflux
from fdmr_plugins.river_routing import heat
from ponds import surface

MODES = ("pondmemory", "launchheat", "noexport")


def outward(g, w, i):
    out = np.bincount(
        g.net.open_pool,
        weights=np.maximum(-w.opening_flow[i].astype(float), 0.0),
        minlength=g.net.pools,
    )
    where = g.qext_pool
    if where.any():
        out += np.bincount(
            g.qext_at[where],
            weights=np.maximum(-w.qext[i, where].astype(float), 0.0),
            minlength=g.net.pools,
        )
    return out


def remove(prior, vol, outflow, dt):
    if np.any(vol <= 0) or np.any(outflow < 0):
        raise ValueError("Invalid pool volume or export")
    fraction = dt * outflow / vol
    if np.any(fraction > 1.0):
        raise ValueError("Pool turnover cannot be resolved")
    loss = prior * fraction
    return prior - loss, loss


def prepare(air, cfg, g, w, sections, clock, at, mode):
    assert mode in MODES
    wet, table = surface(g, w)
    assert (
        table
        == json.loads((Path(__file__).resolve().parent / "ponds.json").read_bytes())[
            "digest"
        ]
    )
    plain = air.step
    if mode != "launchheat":
        air, finalize = pondflux.prepare(
            air, cfg, g, w, sections, clock, at, "pondflux"
        )
        fresh = air.step
    else:
        fresh = plain
    early = np.zeros(g.net.pools)
    add = early.copy()
    gross = early.copy()
    exported = early.copy()
    first = int(25 * 3600 // g.dt)
    history = 0
    rejected = None
    minimum = np.inf
    maximum = -np.inf
    delta = early.copy()

    def update(i, tr, geometry, flow, dt):
        nonlocal history, rejected, minimum, maximum
        if i > at:
            fresh(i, tr, geometry, flow, dt)
            return
        plain(i, tr, geometry, flow, dt)
        assert i == first + history + 1 and not air.future[i]
        history += 1
        if rejected is not None:
            return
        assert np.all(tr.vp > 0) and np.all(wet[i] > 0)
        old_store = early.copy()
        if mode != "noexport":
            early[:], loss = remove(
                old_store, w.pool_volume[i - 1].astype(float), outward(g, w, i), dt
            )
            exported[:] += loss
        hypothetical = tr.cp + early / tr.vp
        if -2.0 <= hypothetical.min() and hypothetical.max() <= 45.0:
            power, state, _ = pondflux.advance(
                hypothetical, tr.vp, wet[i], dt, lambda t: air.flux(i, t)
            )
            early[:] += state
            add[:] += power / heat.RHO_CP
            gross[:] += abs(power / heat.RHO_CP)
        minimum = min(minimum, float(hypothetical.min()))
        maximum = max(maximum, float(hypothetical.max()))
        if not (-2.0 <= minimum <= maximum <= 45.0):
            if mode != "noexport":
                raise ValueError("Pool temperature anomaly outside supported range")
            rejected = {"history_step": history, "min_C": minimum, "max_C": maximum}
            return
        if i == at:
            before = tr.cp.copy()
            tr.cp += early / tr.vp
            delta[:] = tr.cp - before
            air.transferred += float(delta @ tr.vp)
            np.testing.assert_allclose(delta * tr.vp, early, atol=1.0e-6)

    def summary():
        assert history == at - first
        closure = float(
            np.max(abs(add - exported - early) / np.maximum(1.0, gross + abs(exported)))
        )
        if rejected is None:
            assert closure < 1e-7
        future = finalize() if mode != "launchheat" else None
        if future:
            closure = max(closure, future["closure"])
        return {
            "steps": len(clock) - 1 - at,
            "table": table,
            "mean_area_m2": float(wet[at + 1 :].sum() / (len(clock) - 1 - at)),
            "earlier_steps": history,
            "closure": closure if rejected is None else future["closure"],
            "fallback": rejected,
            "initial_C": dict(zip(g.pool_names, delta.tolist(), strict=True)),
            "adjustment_J": float(delta @ w.pool_volume[at] * heat.RHO_CP),
            "earlier_J": None
            if rejected
            else {
                "net": float(add.sum() * heat.RHO_CP),
                "export": float(exported.sum() * heat.RHO_CP),
                "gross": float(gross.sum() * heat.RHO_CP),
            },
            "future": future,
        }

    air.step = update
    return air, summary
