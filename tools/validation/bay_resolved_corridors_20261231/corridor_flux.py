"""Common depth transport, original bank traces and the clipped retained cells."""

import json
from hashlib import sha256
from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from bounds import boundary, shape, traces
from check_bounds import projected
from clipped import external, outside, vertex_outside
from corridor_inputs import archive, catalog, labels, sites, survey
from dual import flux, integrator, recover, topology
from receipt_grid import origin, verify
from resolved import basis
from speed import convention
from support_grid import bary, build, cross
from transit import aperture, quadrature

IDENTITY = "df8187f6851ca78708c305fd66642147d6419339dc2d15be04dc088979af7863"
BAYS = ("basin_central", "basin_south", "basin_pablo", "basin_suisun")


def setup(a):
    data = origin(a)
    verify(a, data)
    cases, _ = archive(a, data)
    record = (a.geom / "bay.json").read_bytes()
    ensure(sha256(record).hexdigest() == IDENTITY, "unknown sub-bays")
    g = json.loads(record)
    expected = ["Central Bay", "South Bay", "San Pablo Bay", "Suisun Bay and Carquinez Strait"]
    ensure(g["mouth"]["bays"]["names"] == expected, "unmapped names")
    regions = np.array(list(g["mouth"]["bays"]["of"]), int)
    ensure(
        np.all(regions[~data.mesh.inside] == 0) and np.sum((regions == 0) & data.mesh.inside) == 19,
        "sub-bay coverage",
    )
    o, s, v, valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    op = integrator(s, t, o)
    area = v.matrix @ np.ones(len(data.fine.xy))
    centre = (v.matrix @ data.fine.xy) / area[:, None]
    weight = bary(centre, o.triangles)
    ensure(np.min(weight) > -1e-7, "clipped area weights")
    bed = v.matrix @ data.fine.bed / area
    kept = data.mesh.depth[data.mesh.tri].mean(1)
    pub = np.array(g["depth_m"], float)
    ensure(np.max(abs(pub - data.mesh.depth)) < 0.0051, "different bed")
    routes = catalog(survey(a))
    owner, _, _ = labels(routes, o)
    masks = sites(owner)
    masks.update({name: regions == k for k, name in enumerate(BAYS, start=1)})
    masks["unassigned"] = data.mesh.inside & (regions == 0)
    _, c, z = convention(a, t)
    shore = boundary(a, t)
    ext = external(t, o)
    profile = basis(data)
    seg = parameters(data.fine, o, s)
    return SimpleNamespace(
        a=a,
        data=data,
        record=g,
        o=o,
        s=s,
        v=v,
        valid=valid,
        area=area,
        weight=weight,
        t=t,
        operator=op,
        raw_bed=bed,
        kept=kept,
        published_bed=pub,
        routes=routes,
        masks=masks,
        regions=regions,
        c=c,
        z=z,
        shore=shore,
        external=ext,
        proj=profile,
        cases=cases,
        segments=seg,
    )


def parameters(fine, o, s):
    i = s.edge
    vec = o.points[i, 1] - o.points[i, 0]

    def along(w):
        pos = np.einsum("ni,nij->nj", w, fine.xy[s.nodes])
        return np.einsum("ki,ki->k", pos - o.points[i, 0], vec) / o.L[i] ** 2

    a, b = along(s.a), along(s.b)
    ensure(np.min(a) > -1e-7 and np.max(b) < 1 + 1e-7 and np.min(b - a) > 0, "segment clipping")
    return SimpleNamespace(a=a, b=b)


def edge_product(h, u, nodes, normal, a, b, length):
    """Exact integral of two linear traces over the stated subinterval."""
    h0, h1 = h[nodes].T
    u0, u1 = np.einsum("kni,ki->kn", u[nodes], normal).T
    m = (a + b) / 2
    dh, du = h1 - h0, u1 - u0
    return length * ((h0 + m * dh) * (u0 + m * du) + (b - a) ** 2 * dh * du / 12)


def divergence(env, h, u):
    # On each retained element the depth and the two velocity components
    # are affine. Their product has linear divergence, integrated exactly by
    # evaluation at the wet footprint's centroid.
    o = env.o
    tri = env.data.mesh.tri
    d = o.triangles[:, 1:] - o.triangles[:, 0, None]
    D = np.linalg.inv(d)
    H = h[tri]
    U = u[tri]
    dh = np.einsum("tjk,tk->tj", D, H[:, 1:] - H[:, 0, None])
    du = np.einsum("tjk,tki->tji", D, U[:, 1:] - U[:, 0, None])
    hbar = np.sum(env.weight * H, axis=1)
    ubar = np.einsum("tk,tki->ti", env.weight, U)
    return env.area * (hbar * np.trace(du, axis1=1, axis2=2) + np.einsum("ti,ti->t", dh, ubar))


def direct_outer(t, b, height, u):
    i = b.sector
    depth = (1 - b.mid) * height[t.node[i]] + b.mid * height[t.node[t.next[i]]]
    return b.portion * depth * 2 * np.einsum("ki,ki->k", u[t.cell[i]], t.outward[i])


def banks(t, o):
    # Include the outward boundary of every clipped water polygon, including
    # the wet owner when a fine and coarse bank lie exactly on top of each other.
    border = np.flatnonzero(~t.shared)
    line = np.stack((t.points[border], t.points[t.next[border]]), axis=1)
    member, cell = shapely.STRtree(shapely.polygons(o.triangles)).query(
        shapely.linestrings(line), predicate="intersects"
    )
    x, y = line[member, 0], line[member, 1]
    a = bary(x, o.triangles[cell])
    b = bary(y, o.triangles[cell])
    d = b - a
    root = np.divide(-a, d, out=np.zeros_like(a), where=d != 0)
    lo = np.max(np.where(d > 0, root, 0), axis=1).clip(0, 1)
    hi = np.min(np.where(d < 0, root, 1), axis=1).clip(0, 1)
    active = (hi - lo > 1e-10) & ~np.any((d == 0) & (a < 0), axis=1)
    touch = np.any((a == 0) & (b == 0), axis=1)
    wet_side = cross(y - x, o.triangles[cell].mean(1) - x) > 0
    use = active & (~touch | wet_side)
    i = border[member[use]]
    lo, hi = lo[use], hi[use]
    part = hi - lo
    length = np.linalg.norm(t.outward[i], axis=1) * 2 * part
    first = np.maximum(np.minimum(hi, 0.5) - lo, 0) * 2
    ensure(np.max(np.bincount(i, part)) <= 1 + 1e-7, "duplicated native bank")
    return SimpleNamespace(
        parent=cell[use],
        sector=i,
        a=a[use] + d[use] * lo[:, None],
        b=a[use] + d[use] * hi[:, None],
        first=first,
        last=2 * part - first,
        on_edge=touch[use],
        length=length,
        mid=(lo + hi) * 0.5,
        portion=part,
        normal=t.outward[i] / np.linalg.norm(t.outward[i], axis=1)[:, None],
    )


def coarse_bank(env, b, h, u):
    nodes = env.data.mesh.tri[b.parent]
    vel = np.einsum("kni,ki->kn", u[nodes], b.normal)
    avg = (b.a + b.b) * 0.5
    diff = b.b - b.a
    return b.length * (
        np.sum(avg * vel, axis=1) * np.sum(avg * h[nodes], axis=1)
        + np.sum(diff * vel, axis=1) * np.sum(diff * h[nodes], axis=1) / 12
    )


def wall_labels(env):
    o = env.o
    edge = {tuple(pair): j for j, pair in enumerate(o.nodes)}
    labels = np.full(len(o.L), "water", dtype=object)
    labels[o.degree == 1] = "unknown"
    for tag, rows in env.record["edges"].items():
        for row in rows:
            i = edge[tuple(sorted(row))]
            ensure(labels[i] == "unknown", "edge overlap")
            labels[i] = tag
    r = env.record["shores"]
    for row, kind in zip(r["edges"], r["types"], strict=True):
        i = edge[tuple(sorted(row))]
        ensure(labels[i] == "unknown", "shore overlap")
        labels[i] = kind
    wall = ~np.isin(labels, ["water", *env.record["edges"].keys()])
    ensure(np.all(o.degree[wall] == 1), "internal shoreline")
    face = np.asarray(o.B.sum(axis=0)).ravel()
    owner = np.asarray(abs(o.B).T @ np.arange(len(o.area)), dtype=int)
    return SimpleNamespace(wall=wall, tag=labels, out=face, owner=owner)


def sample(env, item, b=None):
    o, s, t = env.o, env.s, env.t
    node = o.nodes
    p = projected(item, env.c, env.z)
    h = env.data.fine.bed + p.z
    u = p.velocity
    tr = traces(t, h, u)
    areas = aperture(env.data, s, o, p)
    count = len(o.L)
    f = {}
    net = {}
    side = {}

    def accumulate(v):
        return np.bincount(s.edge, v, minlength=count)

    for name, H, U in (
        ("archived", env.data.mesh.depth + p.stage, p.averaged),
        ("issued", env.published_bed + p.level, p.released),
    ):
        seg = env.segments
        f[name] = accumulate(edge_product(H, U, node[s.edge], o.n[s.edge], seg.a, seg.b, s.L))
        net[name] = divergence(env, H, U)
        verify = abs((o.B @ f[name] - net[name])[env.valid]).max()
        ensure(verify < 1e-5, "clipped affine divergence " + str(verify))
        if b is not None:
            side[name] = coarse_bank(env, b, H, U)
    layers = u[s.cell]
    avg = 0.5 * (s.a + s.b)
    depth = np.sum(avg * h[s.nodes], axis=1)
    f["direct"] = accumulate(s.L * depth * np.einsum("ki,ki->k", layers, o.n[s.edge]))
    moment = h[env.data.fine.tri].mean(1)[:, None] * u
    vertex = env.proj @ moment
    interpolated = np.einsum("ki,kij->kj", avg, vertex[s.nodes])
    f["fine_nodes"] = accumulate(s.L * np.sum(interpolated * o.n[s.edge], axis=1))
    ext = env.external

    def combine(key, correction):
        net[key] = o.B @ f[key] + np.bincount(ext.parent, correction, minlength=len(o.area))

    combine("direct", direct_outer(t, ext, h, u))
    combine("fine_nodes", vertex_outside(t, ext, vertex))
    if b is not None:
        side["direct"] = direct_outer(t, b, h, u)
        side["fine_nodes"] = vertex_outside(t, b, vertex)
    raw = recover(t, h, u, "linear")
    wall = recover(t, h, u, "linear", env.shore.bank)
    bounded, _ = shape(t, raw, tr, "limiter")
    closed, _ = shape(t, wall, tr, "limiter")
    for key, q in (("linear", raw), ("bounded", bounded), ("closed", closed)):
        f[key] = flux(env.operator, q)
        combine(key, outside(t, ext, q))
        if b is not None:
            side[key] = outside(t, b, q)
    return SimpleNamespace(flux=f, net=net, bank=side, area=areas)


def simpson(q):
    ensure(q.shape[0] == 27, "quadrature support")
    return (q[:-1:2] + 4 * q[1::2] + q[2::2]) / 6


def bundle(env):
    bank = banks(env.t, env.o)
    rows = [sample(env, m, bank) for m in quadrature(env.cases)]

    def group(key):
        return {k: np.stack([getattr(r, key)[k] for r in rows]) for k in rows[0].flux}

    source = np.stack([env.v.matrix @ r.z for r in env.cases])
    native = np.stack(
        [env.area * np.sum(env.weight * r.level[env.data.mesh.tri], axis=1) for r in env.cases]
    )
    return SimpleNamespace(
        bank=bank,
        roles=wall_labels(env),
        flux=group("flux"),
        net=group("net"),
        side=group("bank"),
        area=np.stack([r.area for r in rows]),
        source=np.diff(source, axis=0) / 3600,
        native=np.diff(native, axis=0) / 3600,
    )
