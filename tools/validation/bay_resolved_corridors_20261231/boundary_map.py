"""Audit actual geometry where the published Delta meets the pressure mesh."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import Edition
from bounds import shape, traces
from check_bounds import projected
from corridor_flux import edge_product
from dual import flux, recover
from dual_balance import exterior, medians
from native import issued
from route_sections import linear_product
from scipy import sparse
from transit import quadrature


def catalogue(env, extra):
    ed = Edition(env.a.first / "versions/ours")
    pair, _ = issued(ed, env.a.data, env.a.geom, extra)
    pair.validate()
    ensure(
        np.array_equal(pair.clock[:14], [q.time for q in env.cases]), "not the same fourteen hours"
    )
    t, s, o = env.t, env.s, env.o
    edges = env.record["edges"]["delta"]
    ensure(np.array_equal(edges, ed.grid.edges["delta"]), "changed order")
    keys = {tuple(line): i for i, line in enumerate(o.nodes)}
    index = np.array([keys[tuple(sorted(e))] for e in edges])
    sign = -np.asarray(o.B.sum(axis=0)).ravel()[index]
    ensure(np.all(abs(sign) == 1), "non-exterior cut")
    nodes = env.data.mesh.raw_nodes[o.nodes[index]]
    count = len(t.degree)

    def key(x, y):
        return np.minimum(x, y) * count + np.maximum(x, y)

    map_id = key(*nodes.T)
    src = key(t.node, t.node[t.next])
    ext = np.flatnonzero(~t.shared)
    direct = np.isin(map_id, src)
    exact = np.isin(map_id, src[ext])
    oriented = np.full(len(index), -1, int)
    lookup = {int(src[i]): int(i) for i in ext}
    oriented[exact] = np.array([lookup[int(j)] for j in map_id[exact]])
    v = o.n[index] * sign[:, None]
    n = t.outward[oriented]
    ensure(np.max(np.sum(v[exact] * n[exact], axis=1)) < 0, "contrary orientation")
    known = exact & ~t.shared[oriented]
    upstream = exact & env.shore.upstream[oriented]
    # Separately detect collinear fine boundaries inside longer retained edges.
    coincident = (s.a == 0) & (s.b == 0)
    on = np.flatnonzero(np.isin(s.edge, index) & coincident.any(1))
    opposite = np.argmax(coincident[on], axis=1)
    a, b = (s.nodes[on, (opposite + offset) % 3] for offset in (1, 2))
    active = on[np.isin(key(a, b), src[ext])]
    portion = np.bincount(s.edge[active], s.L[active], minlength=len(o.L))[index]
    ensure(np.max(abs(portion[exact] - o.L[index[exact]])) < 1e-5, "exterior coincidence")
    endpoints = np.unique(nodes)
    incident = np.zeros(len(t.degree), bool)
    incident[endpoints] = True
    incident[np.unique(s.nodes[active][(s.a[active] + s.b[active]) > 0])] = True
    roles = []
    for k, i in enumerate(index):
        roles.append(
            {
                "face": int(i),
                "crossing": int(pair.labels[pair.ids[k]]),
                "source_nodes": nodes[k].tolist(),
                "width_m": float(o.L[i]),
                "covered_m": float(s.coverage[i] * o.L[i]),
                "exact_external": bool(known[k]),
                "exact_internal": bool(direct[k] and not exact[k]),
                "original_external_m": float(portion[k]),
                "provisional_upstream": bool(upstream[k]),
            }
        )
    full = np.array([np.all(exact[pair.ids == j]) for j in range(len(pair.labels))])
    inside = np.array([np.all(s.covered[index][pair.ids == j]) for j in range(len(pair.labels))])
    return SimpleNamespace(
        index=index,
        sign=sign,
        ids=pair.ids,
        labels=pair.labels,
        nodes=nodes,
        exact=exact,
        raw=oriented,
        upstream=upstream,
        full=full,
        complete=inside,
        pair=pair,
        incident=incident,
        roles=roles,
    )


def external_rate(env, h, u, pick):
    t = env.t
    i = np.flatnonzero(pick)
    j = t.next[i]
    vel = np.einsum("ki,ki->k", u[t.cell[i]], t.outward[i])
    half = 0.5 * (h[t.node[i]] + h[t.node[j]])
    out = np.zeros(len(t.degree))
    for k in (i, j):
        charge = 0.5 * (h[t.node[k]] + half) * vel
        out += np.bincount(t.node[k], charge, minlength=len(out))
    return out


def groups(env, c):
    t = env.t
    n = len(c.labels)
    eligible = np.flatnonzero(c.full)
    graph = sparse.csr_matrix(
        (np.ones(c.nodes.size), (np.repeat(c.ids, 2), c.nodes.ravel())), shape=(n, len(t.degree))
    )
    _, lab = sparse.csgraph.connected_components(
        (graph @ graph.T)[eligible][:, eligible], directed=False
    )
    results = []
    for component in np.unique(lab):
        tags = eligible[lab == component]
        edges = np.isin(c.ids, tags)
        use = np.zeros(len(t.node), bool)
        use[c.raw[edges]] = True
        vertices = np.unique(c.nodes[edges])
        uncertain = np.intersect1d(vertices, c.nodes[~edges])
        results.append(
            SimpleNamespace(
                columns=tags,
                pick=use,
                vertices=vertices,
                uncertain=uncertain,
                names=[int(c.labels[j]) for j in tags],
            )
        )
    return results


def contacts(env, c, a):
    t = env.t
    o = env.o
    s = env.s
    h = env.data.fine.bed + a.z
    u = a.velocity
    direct = (
        s.L
        * np.sum(0.5 * (s.a + s.b) * h[s.nodes], axis=1)
        * np.sum(o.n[s.edge] * u[s.cell], axis=1)
    )
    tr = traces(t, h, u)
    raw = recover(t, h, u, "linear")
    bounded, _ = shape(t, raw, tr, "limiter")
    out = {
        "source": np.bincount(s.edge, direct, minlength=len(o.L)),
        "linear": flux(env.operator, raw),
        "bounded": flux(env.operator, bounded),
    }
    q = c.index
    issued = edge_product(
        env.published_bed + a.level, a.released, o.nodes[q], o.n[q], 0.0, 1.0, o.L[q]
    )
    values = {k: v[q] * c.sign for k, v in out.items()}
    values["projected"] = issued * c.sign
    exact = c.exact
    j = c.raw[exact]
    k = t.next[j]
    native = -(h[t.node[j]] + h[t.node[k]]) * np.sum(u[t.cell[j]] * t.outward[j], axis=1)
    ensure(np.max(abs(native - values["source"][exact])) < 1e-5, "direct signed pressure transfer")
    return values


def match(env, c):
    rows = [contacts(env, c, projected(r, env.c, env.z)) for r in env.cases]
    pair = c.pair
    H = pair.depth[:14]
    U = pair.normal[:14]
    base = linear_product(H[..., 0], H[..., 1], U[..., 0], U[..., 1]) * pair.length
    values = {k: np.stack([row[k] for row in rows]) for k in rows[0]}
    values["archive"] = base

    def combine(q):
        return np.stack([np.bincount(c.ids, v, minlength=len(c.labels)) for v in q])

    return {k: combine(v) for k, v in values.items()}


def pressure(env, c, sets):
    t = env.t
    raw = []
    scope = []
    for state in quadrature(env.cases):
        p = projected(state, env.c, env.z)
        h = env.data.fine.bed + p.z
        u = p.velocity
        outer = exterior(env, h, u)
        row = dict(outer)
        row["all"] = outer["bank"] + outer["sea"] + outer["upstream"]
        row["linear"] = medians(env, h, u, "linear") + row["all"]
        row["element"] = medians(env, h, u, "element") + row["all"]
        scope.append([external_rate(env, h, u, item.pick)[item.vertices].sum() for item in sets])
        raw.append(row)
    ds = np.array([r.z for r in env.cases])
    storage = np.diff(ds, axis=0) * t.dual_area / 3600
    return {k: np.stack([r[k] for r in raw]) for k in raw[0]}, np.array(scope), storage
