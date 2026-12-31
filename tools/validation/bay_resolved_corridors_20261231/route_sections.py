"""Compare the same physical portion of every section by depth and direction."""

from types import SimpleNamespace

import numpy as np
from acquire import SUPPORT, ensure
from audit import save
from bounds import shape, traces
from check_bounds import projected
from corridor_flux import parameters, setup
from corridor_inputs import depth_groups, parser
from dual import flux, integrator, recover
from receipt_grid import step
from route_geometry import geometry, intersect, sections


def parts(env, geo):
    # Split every source-grid segment where the affine still depth crosses
    # one of the fixed thresholds. Preserve exact tributary widths.
    f = env.data.fine
    og = geo.section
    s = intersect(og, f)
    ensure(np.all(s.covered) and not s.duplicate, "incomplete common source")
    ha = np.sum(f.bed[s.nodes] * s.a, axis=1)
    hb = np.sum(f.bed[s.nodes] * s.b, axis=1)
    roots = np.divide(
        np.array([1.6, 4.0, 10.0])[None, :] - ha[:, None],
        (hb - ha)[:, None],
        out=np.zeros((len(ha), 3)),
        where=hb[:, None] != ha[:, None],
    )
    knots = np.sort(
        np.column_stack((np.zeros(len(ha)), roots.clip(0, 1), np.ones(len(ha)))), axis=1
    )
    widths = np.diff(knots, axis=1)
    i, j = np.nonzero(widths > 1e-10)

    def at_fraction(w):
        return (1 - w[:, None]) * s.a[i] + w[:, None] * s.b[i]

    a = at_fraction(knots[i, j])
    b = at_fraction(knots[i, j + 1])
    seg = SimpleNamespace(
        a=a, b=b, nodes=s.nodes[i], cell=s.cell[i], edge=np.arange(len(i)), L=s.L[i] * widths[i, j]
    )
    points = np.stack([np.einsum("ki,kij->kj", w, f.xy[seg.nodes]) for w in (a, b)], axis=1)
    o = sections(points)
    ensure(
        np.max(abs(o.L - seg.L)) < 1e-6 and np.max(abs(o.n - og.n[s.edge[i]])) < 1e-4,
        "incorrect width or normal",
    )
    counted = np.bincount(s.edge[i], seg.L, minlength=len(geo.accepted))
    ensure(np.max(abs(counted - og.L)) < 1e-5, "width conservation")
    retained = intersect(o, env.data.mesh)
    ensure(np.all(retained.covered), "incomplete retained pieces")
    p = parameters(env.data.mesh, o, retained)
    depth = np.sum(0.5 * (a + b) * f.bed[seg.nodes], axis=1)
    return SimpleNamespace(
        o=o,
        s=seg,
        hard=retained,
        parameters=p,
        depth=depth,
        route=s.edge[i],
        operator=integrator(seg, env.t, o),
    )


def linear_product(v0, v1, u0, u1):
    return 0.25 * (v0 + v1) * (u0 + u1) + (v1 - v0) * (u1 - u0) / 12


def cell_faces(part, hr, velocity, start, stop):
    s = part.hard
    p = part.parameters
    i = s.edge
    n = part.o.n[i]
    coeff = np.einsum("kni,ki->kn", velocity[s.nodes], n)
    u0, u1 = [np.sum(coeff * w, axis=1) for w in (s.a, s.b)]
    h0, h1 = [np.sum(hr[s.nodes] * w, axis=1) for w in (s.a, s.b)]
    d0 = start[i] + p.a * (stop - start)[i]
    d1 = start[i] + p.b * (stop - start)[i]

    def acc(a, b):
        return np.bincount(i, s.L * linear_product(a, b, u0, u1), minlength=len(start))

    return acc(h0, h1), acc(d0, d1)


def hourly(env, part, case, read):
    t = env.t
    r = projected(case, env.c, env.z)
    h = env.data.fine.bed + r.z
    u = r.velocity
    o, s = part.o, part.s
    a = np.sum(h[s.nodes] * s.a, axis=1)
    b = np.sum(h[s.nodes] * s.b, axis=1)
    area = s.L * 0.5 * (a + b)
    direct = area * np.sum(u[s.cell] * o.n, axis=1)
    c, z = env.c[s.cell], env.z[s.cell]
    x, y = read.u[:, s.cell].astype(float), read.v[:, s.cell].astype(float)
    speed = (c * x - z * y) * o.n[:, 0] + (z * x + c * y) * o.n[:, 1]
    weights = env.data.sigma[:, None]
    layers = area * speed * weights
    ensure(np.max(abs(layers.sum(0) - direct)) < 1e-6, "vertical mean")
    gross = np.sum(abs(layers), axis=0)
    contrast = (speed[0] - speed[-1]) ** 2 * area
    tr = traces(t, h, u)
    original = recover(t, h, u, "linear")
    wall = recover(t, h, u, "linear", env.shore.bank)
    bounded, _ = shape(t, original, tr, "limiter")
    closed, _ = shape(t, wall, tr, "limiter")
    result = {
        "direct": direct,
        "bounded": flux(part.operator, bounded),
        "closed": flux(part.operator, closed),
        "linear": flux(part.operator, original),
    }
    for key, H, U in [
        ("issued", env.published_bed + r.level, r.released),
        ("archived", env.data.mesh.depth + r.stage, r.averaged),
    ]:
        result[key], result[key + "_source_depth"] = cell_faces(part, H, U, a, b)
    vertex = env.proj @ (h[env.data.fine.tri].mean(1)[:, None] * u)
    vel = np.einsum("kni,kn->ki", vertex[s.nodes], 0.5 * (s.a + s.b))
    result["fine_nodes"] = s.L * np.sum(vel * o.n, axis=1)
    return SimpleNamespace(area=area, gross=gross, contrast=contrast, values=result)


def norm(x):
    return float(np.sqrt(np.mean(x * x)))


def score(rows, part, active, selected, details=False):
    take = selected[part.route] & active
    if not np.any(take):
        return None
    count = np.unique(part.route[take])
    bins = np.searchsorted(count, part.route[take])

    def matrix(x):
        return np.stack([np.bincount(bins, q, minlength=len(count)) for q in x])

    def field(name):
        return np.stack([x.values[name][take] for x in rows])

    area = np.stack([x.area[take] for x in rows])
    cover = matrix(area)
    raw = field("direct")
    control = matrix(raw)
    gross = sum(r.gross[take].sum() for r in rows)
    shear = sum(r.contrast[take].sum() for r in rows)
    out = {}
    for name in rows[0].values:
        val = field(name)
        total = matrix(val)
        change = (val - raw) / area
        opposed = (val * raw < 0) & (abs(val) > 0.1 * area) & (abs(raw) > 0.1 * area)
        result = {
            "section_error_m3_s": norm(total - control),
            "net_rms_m3_s": norm(total),
            "speed_rms_m_s": norm(total / cover),
            "section_error_m_s": norm((total - control) / cover),
            "active_section_reversals": int(
                np.sum(
                    (total * control < 0)
                    & (abs(total) > 0.1 * cover)
                    & (abs(control) > 0.1 * cover)
                )
            ),
            "local_speed_rms_m_s": float(np.sqrt(np.sum(change**2 * area) / area.sum())),
            "active_opposed_area_pct": float(100 * area[opposed].sum() / area.sum()),
            "gross_ratio": float(abs(val).sum() / gross),
        }
        if details:
            result.update(
                peak_positive_m3_s=float(total.max()),
                peak_negative_m3_s=float(total.min()),
                mean_m3_s=float(total.mean()),
            )
        out[name] = result
    source_depth = matrix(field("issued_source_depth"))
    issued = matrix(field("issued"))
    velocity = source_depth - control
    geometry = issued - source_depth
    combined = issued - control
    ensure(np.max(abs(velocity + geometry - combined)) < 1e-6, "decomposition")
    return {
        "sections": len(count),
        "width_m": float(part.s.L[take].sum()),
        "mean_wet_area_m2": float(cover.mean()),
        "source_surface_bed_rms_m_s": float(np.sqrt(shear / area.sum())),
        "vertical_gross_loss_pct": float(100 * (1 - abs(raw).sum() / gross)),
        "in_section_gross_loss_pct": float(100 * (abs(raw).sum() - abs(control).sum()) / gross),
        "pieces": int(take.sum()),
        "velocity_rms_m3_s": norm(velocity),
        "geometry_rms_m3_s": norm(geometry),
        "velocity_share_squared_error": float(np.sum(velocity * combined) / np.sum(combined**2))
        if np.sum(combined**2) > 1e-10
        else None,
        "comparison": out,
    }


def report(a, env):
    geo = geometry(env)
    part = parts(env, geo)
    rows = [
        hourly(env, part, r, step(a, env.data, k)) for k, r in zip(SUPPORT, env.cases, strict=True)
    ]
    route = geo.accepted // 7
    groups = {r.name: route == r.index for r in env.routes[:6]}
    groups["transfer"] = route >= 2
    tests = {}
    for key, group in groups.items():
        tests[key] = {
            name: score(rows, part, active, group)
            for name, active in depth_groups(part.depth).items()
        }
    detail = []
    for j, k in enumerate(geo.accepted):
        summary = score(
            rows, part, np.ones(len(part.depth), bool), np.arange(len(geo.accepted)) == j, True
        )
        retained = {
            name: m
            for name, m in summary.pop("comparison").items()
            if name in ("issued", "direct", "bounded")
        }
        detail.append(dict(index=int(k), **summary, comparison=retained))
    return {"frames": len(rows), "groups": tests, "individual": detail}


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(a, setup(a)))
