"""Do the two pressure grids admit the same water transport at once?"""

from collections import Counter
from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save
from bounds import traces
from check_bounds import projected
from clipped import outside
from corridor_flux import setup, simpson
from corridor_inputs import depth_groups, parser
from dual import recover
from local_lift import limits
from paired_budget import actual, antisymmetric, maxabs, solve, span, variables
from regional_check import rate
from transit import aperture, quadrature


def diagnose(env, q, tr, raw, area, direct, flows, cell):
    o = env.o
    slots = np.where(q.wet == cell)[0]
    if len(slots) == 0:
        return None
    factors = (q.H @ q.F).getrow(slots[0]).toarray().ravel()
    contribution = factors * q.base
    active = abs(contribution) > 1e-7
    total = np.sum(contribution)
    check = o.B @ (flows["bounded"] - q.initial)
    ensure(abs(total - check[cell]) < 1e-7, "local attribution")
    causes = []
    for j in np.flatnonzero(active):
        i = tr.i[q.use][j]
        base = raw.r[i]
        a = tr.area[q.use][j]
        causes.append(
            {
                "vertex": int(env.t.node[i]),
                "half": int(i),
                "m3_s": float(contribution[j]),
                "weight": float(factors[j]),
                "area_m2": float(a),
                "initial_m_s": float(base / a),
                "trace_a_m_s": float(tr.own[q.use][j] / a),
                "trace_b_m_s": float(tr.other[q.use][j] / a),
                "guarded_m_s": float((base + q.base[j]) / a),
            }
        )
    faces = o.B.getrow(cell).indices
    edges = [
        {
            "face": int(k),
            "area_m2": float(area[k]),
            "source_m_s": float(direct[k] / area[k]),
            "speeds": {name: float(value[k] / area[k]) for name, value in flows.items()},
        }
        for k in faces
    ]
    return {"increment_m3_s": float(total), "edges": edges, "causes": causes}


def trial(env, state, focus):
    s, o, t = env.s, env.o, env.t
    a = projected(state, env.c, env.z)
    u = a.velocity
    h = env.data.fine.bed + a.z
    area = aperture(env.data, s, o, a)
    depth = np.sum(0.5 * (s.a + s.b) * h[s.nodes], axis=1)
    direct = np.bincount(
        s.edge, s.L * depth * np.sum(o.n[s.edge] * u[s.cell], axis=1), minlength=len(o.L)
    )
    tr = traces(t, h, u)
    raw = recover(t, h, u, "linear")
    guard = limits(t, h, tr, raw)
    q = span(env, tr, guard, raw, area, direct)
    plain = variables(q, False)
    extra = variables(q, True)
    flow = {"linear": q.initial}
    check = {}
    for label, b in {
        "bounded": plain,
        "sector": plain,
        "retained": plain,
        "diagonal": extra,
    }.items():
        if label == "bounded":
            d = q.base
            status = "reference"
        else:
            status, d = solve(q, b, label, True)
            if d is None:
                d = np.r_[q.base, np.zeros(len(b.scale) - len(q.base))]
        values, errors, info = actual(env, raw, tr, q, b, d)
        check[label] = dict(status=status, errors=errors, **info)
        flow[label] = values
    exact = {}
    for variant, b in [("paired", plain), ("diagonal", extra)]:
        for kind in ("edge", "cell"):
            reason, _x = solve(q, b, kind, False)
            exact[variant + "_" + kind] = reason
    change = outside(t, env.external, raw)
    ext = np.bincount(env.external.parent, change, minlength=len(o.area))
    budget = {k: o.B @ value + ext for k, value in flow.items()}
    focus_record = diagnose(env, q, tr, raw, area, direct, flow, focus)
    return SimpleNamespace(
        flow=flow,
        direct=direct,
        budget=budget,
        area=area,
        checks=check,
        exact=exact,
        record=focus_record,
    )


def checks(rows):
    exact = {k: dict(Counter(v.exact[k] for v in rows)) for k in rows[0].exact}
    tests = {}
    for key in rows[0].checks:
        items = [r.checks[key] for r in rows]
        record = {"status": dict(Counter(v["status"] for v in items))}
        for k in items[0]["errors"]:
            record[k] = max(v["errors"][k] for v in items)
        for k in items[0]:
            if k in ("errors", "status"):
                continue
            op = max if k.startswith("max_") else sum
            record[k] = op(v[k] for v in items)
        tests[key] = record
    return {"exact": exact, "tests": tests}


def region(env, site, water, speed, area, source):
    o = env.o
    chosen = (abs(o.B).T @ site.astype(float) == 2) & env.s.covered
    groups = {}
    for key, mask in depth_groups(env.kept).items():
        sel = site & mask
        if not sel.any():
            continue
        groups[key] = {k: rate(w[:, sel], env.area[sel]) for k, w in water.items()}
    changes = {}
    if chosen.any():
        ref = source[:, chosen]
        a = area[:, chosen]
        for k, value in speed.items():
            y = value[:, chosen]
            changes[k] = {
                "active": int(np.sum((y * ref < 0) & (abs(y) > 0.1 * a) & (abs(ref) > 0.1 * a))),
                "rms_m_s": float(np.sqrt(np.average(((y - ref) / a) ** 2, weights=a))),
                "material": int(np.sum(abs(y - ref) > 0.1 * a + 0.1 * abs(ref))),
            }
    score = {}
    base = water["bounded"][:, site]
    for k, y in water.items():
        gain = np.sum((y[:, site] ** 2 - base**2), axis=0)
        score[k] = {"improved": int(np.sum(gain < -1e-6)), "worse": int(np.sum(gain > 1e-6))}
    return {"water": groups, "velocity": changes, "cell_changes": score}


def report(env):
    env.anti = antisymmetric(env)
    focus = 12448
    ensure(env.masks["san_pablo"][focus], "reordered mesh")
    rows = [trial(env, state, focus) for state in quadrature(env.cases)]
    source = np.stack([r.direct for r in rows])
    area = np.stack([r.area for r in rows])
    speed = {k: np.stack([r.flow[k] for r in rows]) for k in rows[0].flow}
    storage = np.diff(np.stack([env.v.matrix @ r.z for r in env.cases]), axis=0) / 3600
    budget = {k: simpson(np.stack([r.budget[k] for r in rows])) + storage for k in rows[0].flow}
    masks = env.masks.copy()
    masks["pablo_other"] = env.masks["san_pablo"] & (np.arange(len(env.area)) != focus)
    details = {k: region(env, m, budget, speed, area, source) for k, m in masks.items()}
    direct = budget["bounded"][:, focus] - budget["linear"][:, focus]
    spot = {
        "cell": focus,
        "retained_area_m2": float(env.o.area[focus]),
        "wet_area_m2": float(env.area[focus]),
        "complete": bool(env.valid[focus]),
        "peak_storage_m3_s": maxabs(storage[:, focus]),
        "peak_change_m3_s": maxabs(direct),
        "rates": {k: rate(w[:, focus, None], env.area[[focus]]) for k, w in budget.items()},
        "samples": [r.record for r in rows],
    }
    return {"steps": len(rows), "checks": checks(rows), "geography": details, "focus": spot}


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(setup(a)))
