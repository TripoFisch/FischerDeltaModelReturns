"""Causal concentration inputs and a prescribed forecast water sequence."""

from types import SimpleNamespace

import numpy as np
from acquire import PROPERTIES, SUPPORT, ensure
from audit import save, utc
from check_bounds import projected
from corridor_flux import setup
from corridor_inputs import depth_groups, parser
from directional import orientation
from dual_balance import medians
from dual_geometry import allocate, exact_area, groups, overlap
from dual_links import paths
from receipt_grid import step
from transit import quadrature

FIELDS = ("salinity", "temperature")
BLOCK = 1800.0
MAX_CFL = 0.65


def prepare(a):
    env = setup(a)
    W = overlap(env)
    H = exact_area(env)
    G, _ = groups(env, "length")
    g = allocate(env, G, W, H)
    x = paths(env, g)
    o = orientation(g, x)
    cases = env.cases[:13]
    ensure(sorted(PROPERTIES) == [4, 8, 12, 16], "different property cohort")
    times = np.array([c.time for c in cases])
    ensure(np.all(np.diff(times) == 3600), "hourly water support")
    t = env.t
    i = x.idx
    vertex = t.node[i]
    other = t.node[t.next[i]]
    original = env.data.fine.bed
    volumes = []
    streams = []
    maximum = 0.0
    for case in quadrature(cases):
        r = projected(case, env.c, env.z)
        h = original + r.z
        vol = G @ (t.dual_area * h)
        ensure(np.min(vol) > 0, "nonpositive carrier")
        volumes.append(vol)
        z = 0.5 * (0.5 * (h[vertex] + h[other]) + h[t.p[t.cell[i]]].mean(1))
        rate = z * x.lines.L * np.einsum("ki,ki->k", r.velocity[t.cell[i]], x.lines.n) * o.sign
        forth = o.links @ np.maximum(rate, 0.0)
        back = o.links @ np.maximum(-rate, 0.0)
        err = np.max(abs(o.owner @ (forth - back) - G @ medians(env, h, r.velocity, "linear")))
        ensure(err < 1e-6, "aggregate rates do not match pressure")
        maximum = max(maximum, float(err))
        streams.append([forth, back])
    V = np.stack(volumes)
    Q = np.array(streams)
    small = np.minimum(V[:-1], V[1:])
    fast = np.maximum(Q[:-1], Q[1:])
    incoming = (abs(o.owner).tocsr() @ (fast[:, 0] + fast[:, 1]).T).T
    # Use the incoming rate at each owner. Each positive directed stream
    # enters only its downstream owner. The full incident sum is an upper bound.
    right = o.right
    left = o.left
    influx = np.stack(
        [
            np.bincount(right, w[0], minlength=len(g.area))
            + np.bincount(left, w[1], minlength=len(g.area))
            for w in fast
        ]
    )
    ensure(np.min(incoming - influx) > -1e-6, "inconsistent orientation")
    courant = BLOCK * influx / small
    counts = np.maximum(1, np.ceil(courant.max(1) / MAX_CFL).astype(np.int64))
    excess = np.max(courant / counts[:, None])
    ensure(excess <= MAX_CFL + 1e-9, "unstable substeps")
    # Samples are 30 minutes apart. Linearly interpolate directed rates so
    # that each stream stays nonnegative and use the same clock for all trials.
    signed = Q[:, 0] - Q[:, 1]
    integral = 0.5 * (signed[:-1] + signed[1:])
    matched = integral.reshape(12, 2, -1).mean(1)
    quadrature_gap = np.max(abs(matched - (signed[0:-1:2] + 4 * signed[1::2] + signed[2::2]) / 6))
    rates = integral @ o.owner.T
    volume_increment = np.diff(V, axis=0) + BLOCK * rates
    info = {
        "first": utc(times[0]),
        "last": utc(times[-1]),
        "owners": len(g.area),
        "links": len(x.ends),
        "medians": len(i),
        "max_owner_error_m3_s": maximum,
        "half_steps": counts.tolist(),
        "steps": int(counts.sum()),
        "max_courant": float(excess),
        "min_volume_m3": float(V.min()),
        "coarse_integration_delta_m3_s": float(quadrature_gap),
    }
    scopes = {
        "san_pablo": g.masks["san_pablo"],
        "transfer": g.masks["transfer"],
        **{k: r for k, r in g.masks.items() if k.startswith("basin_") or k == "bay_all"},
    }
    for key in ("san_pablo", "transfer"):
        for name, band in depth_groups(g.depth).items():
            if name in ("core", "transition", "channel", "shallow"):
                scopes[key + "_" + name] = g.masks[key] & band
    sites = {}
    for name, pick in scopes.items():
        sites[name] = pick & g.complete
        if name in ("san_pablo", "transfer", "bay_all", "basin_suisun"):
            sites[name + "_inside"] = pick & g.complete & ~g.boundary
            sites[name + "_bank"] = pick & g.complete & g.boundary
    info["coverage"] = {
        k: {
            "count": int(v.sum()),
            "km2": float(g.area[v].sum() / 1e6),
            "absolute_fraction": float(np.sum(abs(volume_increment[:, v])) / np.sum(V[0, v])),
            "signed_fraction": float(np.sum(volume_increment[:, v]) / np.sum(V[0, v])),
        }
        for k, v in sites.items()
        if v.any()
    }
    return SimpleNamespace(
        a=a,
        env=env,
        g=g,
        V=V,
        Q=Q,
        counts=counts,
        o=o,
        info=info,
        sites=sites,
        residual=volume_increment,
        times=times,
    )


def read_property(p, k):
    ensure(k in (0, 4, 8, 12), "unsupported property frame")
    sample = step(p.a, p.env.data, SUPPORT[k])
    ensure(
        set(sample.quality) == set(FIELDS) and np.array_equal(sample.level, p.env.cases[k].z),
        "forecast field mismatch",
    )
    h = p.env.data.fine.bed + sample.level
    mass = p.env.t.dual_area * h
    ensure(np.max(abs(p.g.G @ mass - p.V[2 * k])) < 1e-6, "pressure mismatch")
    c = np.stack(
        [(p.g.G @ (mass * (p.env.data.sigma @ sample.quality[key]))) / p.V[2 * k] for key in FIELDS]
    )
    ensure(np.isfinite(c).all(), "missing property")
    return c


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, prepare(a).info)
