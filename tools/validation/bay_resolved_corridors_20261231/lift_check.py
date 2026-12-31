"""Check whether bounded circulation can retain the original area budgets."""

from collections import Counter
from types import SimpleNamespace

import numpy as np
from audit import save
from bounds import traces
from check_bounds import projected
from clipped import outside
from corridor_flux import setup, simpson
from corridor_inputs import depth_groups, parser
from dual import flux, recover
from local_lift import coupled, limits, midpoint, potential, repair
from pyproj import Transformer
from regional_check import rate
from transit import aperture, quadrature


def trial(env, item):
    r = projected(item, env.c, env.z)
    t, s, o = env.t, env.s, env.o
    h = env.data.fine.bed + r.z
    u = r.velocity
    tr = traces(t, h, u)
    base = recover(t, h, u, "linear")
    b = limits(t, h, tr, base)
    raw = env.data.mesh.raw_nodes
    runs = {"bounded": (potential(t), {}), "midpoint": midpoint(t, tr, b)}
    if b.bad.any():
        for k, extended in (("star", False), ("centroid", True)):
            runs[k] = coupled(t, tr, b, raw, extended)
    else:
        for k in ["star", "centroid"]:
            runs[k] = (potential(t), {"strict": "no excess", "relaxed": None})
    masks = {}
    states = {"linear": base}
    for key, (p, check) in runs.items():
        if p is None:
            check["fallback"] = "unchanged bounded"
            p = potential(t)
        states[key], info = repair(env, base, tr, b, p)
        masks[key] = dict(**check, **info)
    fluxes = {}
    divergence = {}
    for key, q in states.items():
        fluxes[key] = flux(env.operator, q)
        correction = outside(t, env.external, q)
        divergence[key] = o.B @ fluxes[key] + np.bincount(
            env.external.parent, correction, minlength=len(o.area)
        )
    area = aperture(env.data, s, o, r)
    depth = np.sum(0.5 * (s.a + s.b) * h[s.nodes], axis=1)
    direct = np.bincount(
        s.edge, s.L * depth * np.sum(o.n[s.edge] * u[s.cell], axis=1), minlength=len(o.L)
    )
    return SimpleNamespace(flow=fluxes, div=divergence, area=area, direct=direct, checks=masks)


def aggregate(rows):
    result = {}
    for key in rows[0].checks:
        tests = [r.checks[key] for r in rows]
        item = {}
        for name in ["strict", "relaxed", "fallback"]:
            item[name] = dict(Counter(str(r.get(name)) for r in tests if r.get(name) is not None))
        for name in ["primal_fallback", "sum_speed_excess", "active_fine", "diagonal_post_limit"]:
            item[name] = sum(r[name] for r in tests)
        for name in [
            "integral_m3_s",
            "budget_m3_s",
            "subtriangle_m3_s",
            "max_median_increment_m_s",
            "max_diagonal_increment_m_s",
            "sector_change_m3_s",
        ]:
            item[name] = max(r[name] for r in tests)
        result[key] = item
    return result


def diagnose(env, water, mask):
    # The worst discrepancy is identified after scoring the whole area.
    before = water["linear"]
    bounded = water["bounded"]
    weight = (bounded**2 - before**2).sum(0) / env.area
    ids = np.flatnonzero(mask)
    order = ids[np.argsort(-weight[ids])]
    x, y = env.o.triangles[order[0]].mean(0)
    lon, lat = Transformer.from_crs(26942, 4269, always_xy=True).transform(x, y)
    total = float(np.sum(bounded[:, ids] ** 2 / env.area[ids]))
    return {
        "cell": int(order[0]),
        "lon": float(lon),
        "lat": float(lat),
        "depth_m": float(env.kept[order[0]]),
        "top_increment_share": float(weight[order[0]] / total),
        "first_five_increment_share": float(weight[order[:5]].sum() / total),
    }


def report(env):
    rows = [trial(env, c) for c in quadrature(env.cases)]
    tests = aggregate(rows)
    heights = np.stack([env.v.matrix @ r.z for r in env.cases])
    change = np.diff(heights, axis=0) / 3600
    flows = {k: np.stack([r.flow[k] for r in rows]) for k in rows[0].flow}
    water = {k: simpson(np.stack([r.div[k] for r in rows])) + change for k in rows[0].flow}
    direct = np.stack([r.direct for r in rows])
    area = np.stack([r.area for r in rows])
    o = env.o
    regions = {}
    for name, mask in env.masks.items():
        by_group = {}
        for key, depth in depth_groups(env.kept).items():
            use = mask & depth
            if not use.any():
                continue
            by_group[key] = {k: rate(q[:, use], env.area[use]) for k, q in water.items()}
        wet = (abs(o.B).T @ mask.astype(float) == 2) & env.s.covered
        velocity = {}
        if np.any(wet):
            for k, F in flows.items():
                q = F[:, wet]
                source = direct[:, wet]
                support = area[:, wet]
                delta = (q - source) / support
                velocity[k] = {
                    "active": int(
                        np.sum(
                            (q * source < 0)
                            & (abs(q) > 0.1 * support)
                            & (abs(source) > 0.1 * support)
                        )
                    ),
                    "error_m_s": float(np.sqrt(np.average(delta**2, weights=support))),
                    "material": int(np.sum(abs(delta) > 0.1 + 0.1 * abs(source) / support)),
                }
        regions[name] = {
            "water": by_group,
            "velocity": velocity,
            "worst": diagnose(env, water, mask),
        }
    return {"steps": len(rows), "candidates": tests, "regions": regions}


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(setup(a)))
