"""Connected east-side pressure volumes and a signed check of river forcing."""

from pathlib import Path

import numpy as np
from acquire import ensure
from audit import save
from boundary_check import score
from boundary_map import catalogue, match, pressure
from check_bounds import projected
from corridor_flux import setup, simpson
from corridor_inputs import parser
from dual import recover
from dual_geometry import exact_area
from junction_shape import compounds, outline, registers
from pyproj import Transformer
from regional_check import rms
from transit import quadrature


def describe(values):
    return {
        "mean_m3_s": float(values.mean()),
        "rms_m3_s": rms(values),
        "minimum_m3_s": float(values.min()),
        "maximum_m3_s": float(values.max()),
    }


def decompose(ours, supply, branch, single):
    here = branch - single
    other = (ours - branch) - (supply - single)
    complete = ours - supply
    ensure(abs(here + other - complete).max() < 1e-6, "partition")
    gross = float(abs(here).sum() + abs(other).sum())
    return {
        "net": describe(complete),
        "at_46": describe(here),
        "others": describe(other),
        "opposite": int(np.sum(here * other < 0)),
        "absolute_cancellation_pct": float(100 * (1 - abs(complete).sum() / gross)),
        "ratio_to_junction_rms": float(rms(complete) / rms(here)),
    }


def check(env, c, mode, hold, outflow, states):
    t = env.t
    i = np.flatnonzero(hold[t.node] != hold[t.node[t.next]])
    signs = np.where(hold[t.node[i]], 1.0, -1.0)
    west = []
    gross = []
    for a in states:
        r = projected(a, env.c, env.z)
        h = env.data.fine.bed + r.z
        q = recover(t, h, r.velocity, mode)
        west.append(np.sum(signs * q.median[i]))
        gross.append(np.sum(abs(q.median[i])))
    west = np.asarray(west)
    err = float(np.max(abs(west - outflow)))
    ensure(err < 1e-6, "east-volume control and westward section disagree")
    return {
        "medians": len(i),
        "peak_sum_error_m3_s": err,
        "rate_m3_s": describe(simpson(west)),
        "mean_absolute_m3_s": float(np.mean(simpson(np.array(gross)))),
    }


def transect(env, c, x, values, states, g, ts, local, change, exact):
    t = env.t
    east = env.data.fine.xy[:, 0] >= x
    ensure(np.all(east[g.vertices]), "partially included junction")
    links = east[c.nodes]
    cuts = []
    blocked = []
    for j in range(len(c.labels)):
        members = links[c.ids == j]
        if members.all():
            cuts.append(j)
        elif members.any():
            blocked.append(int(c.labels[j]))
    chosen = np.asarray(cuts, int)
    ensure(not blocked, "incomplete contacts " + str(blocked))
    public = {
        k: np.sum(0.5 * (v[:-1, chosen] + v[1:, chosen]), 1)
        for k, v in values.items()
        if k in ("projected", "archive")
    }
    network = c.pair.target[:14]

    def inlet(ids):
        q = network[:, ids].sum(1)
        return 0.5 * (q[:-1] + q[1:])

    requested = inlet(chosen)
    branch = inlet(g.columns)
    projected_exterior = -simpson(ts["all"][:, east].sum(1))
    exterior = {k: -simpson(ts[k][:, east].sum(1)) for k in ("upstream", "bank", "sea")}
    ensure(np.max(abs(sum(exterior.values()) - projected_exterior)) < 1e-6, "missing exterior")
    original = -simpson(local[:, 0])
    components = {"source_exterior": decompose(requested, projected_exterior, branch, original)}
    checks = {}
    projected_sums = {k: score(series, requested) for k, series in public.items()}
    stage = exact[:, east].sum(1)
    storage = change[:, east].sum(1)
    for mode in ("linear", "element"):
        west = (ts[mode][:, east] - ts["all"][:, east]).sum(1)
        need = simpson(west) + stage
        need46 = simpson(ts[mode][:, g.vertices].sum(1) - local[:, 0]) + change[:, g.vertices].sum(
            1
        )
        result = check(env, c, mode, east, west, states)
        checks[mode] = dict(
            requirement=describe(need),
            target_minus_required=score(requested, need),
            exterior_minus_required=score(projected_exterior, need),
            **result,
            lumped_required=describe(simpson(west) + storage),
        )
        components[mode] = decompose(requested, need, branch, need46)
    hours = dict(
        supplied=requested,
        at_46=branch,
        all_external=projected_exterior,
        own_external=original,
        storage=stage,
        **public,
        **exterior,
    )
    return {
        "easting_m": float(x),
        "pressure_vertices": int(east.sum()),
        "section_measure_km2": float(t.dual_area[east].sum() / 1.0e6),
        "selected": [int(c.labels[k]) for k in chosen],
        "unsupported": blocked,
        "checks": checks,
        "numerical": projected_sums,
        "decomposition": components,
        "series": {k: v.tolist() for k, v in hours.items()},
    }


def report(env):
    c = catalogue(env, env.a.delta.resolve())
    reg = registers(env, c)
    chains, _ = outline(env, c, reg)
    terminal = next(i for i in compounds(env, c, reg, chains) if i.terminal == 46)
    ensure(terminal.names == [51, 300] and len(terminal.uncertain) == 0, "unmatched terminal")
    loc = Transformer.from_crs(4326, 26942, always_xy=True)
    states = list(quadrature(env.cases))
    ts, local, change = pressure(env, c, [terminal])
    exact = (exact_area(env) @ np.diff(np.stack([c.z for c in env.cases]), axis=0).T).T / 3600
    values = match(env, c)
    cuts = {}
    for lon in (-121.90, -122.15):
        x, _ = loc.transform(lon, 38.03)
        cuts[str(lon)] = transect(env, c, x, values, states, terminal, ts, local, change, exact)
    return cuts


if __name__ == "__main__":
    p = parser()
    p.add_argument("--delta", type=Path, required=True)
    p.add_argument("--arcs", type=Path, required=True)
    a = p.parse_args()
    save(a.out, report(setup(a)))
