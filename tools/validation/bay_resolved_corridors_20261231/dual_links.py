"""Keep opposed median transfers separate even between the same pressure owners."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from audit import save
from corridor_flux import setup
from corridor_inputs import parser
from dual_balance import medians
from dual_geometry import allocate, exact_area, groups, overlap
from route_geometry import intersect, sections
from route_sections import linear_product
from scipy import sparse


def paths(env, g):
    t = env.t
    ensure(g.G.nnz == len(t.degree), "unrepresented original component")
    owner = g.G.tocsc().indices
    head = owner[t.node]
    other = owner[t.node[t.next]]
    idx = np.flatnonzero(head != other)
    lines = sections(np.stack((t.mid[idx], t.centre[idx]), axis=1))
    ensure(np.max(abs(lines.n * lines.L[:, None] - t.median[idx])) < 1e-7, "wrong face order")
    j = head[idx]
    k = other[idx]
    direction = np.where(j < k, 1.0, -1.0)
    pair = np.column_stack((np.minimum(j, k), np.maximum(j, k)))
    unique, link = np.unique(pair, axis=0, return_inverse=True)
    link = link.ravel()
    operator = sparse.csr_matrix(
        (direction, (link, np.arange(len(idx)))), shape=(len(unique), len(idx))
    )
    p = intersect(lines, env.data.mesh)
    return SimpleNamespace(
        idx=idx, lines=lines, j=j, k=k, ends=unique, operator=operator, support=p, link=link
    )


def issued(env, q, case):
    cut = q.support
    vel = np.einsum("kni,ki->kn", case.released[cut.nodes], q.lines.n[cut.edge])
    h = (env.published_bed + case.level)[cut.nodes]
    ua, ub = [np.sum(vel * w, axis=1) for w in (cut.a, cut.b)]
    ha, hb = [np.sum(h * w, axis=1) for w in (cut.a, cut.b)]
    signed = linear_product(ha, hb, ua, ub) * cut.L
    return np.bincount(cut.edge, signed, minlength=len(q.idx))


def collect(env, g, x):
    i = x.idx
    t = env.t
    frames = []
    errors = {}
    for orig in env.cases:
        h = env.data.fine.bed + orig.z
        u, v = orig.velocity.T
        velocity = np.column_stack((u * env.c - v * env.z, u * env.z + v * env.c))
        mean = h[t.p[t.cell[i]]].mean(1)
        mid = 0.5 * (h[t.node[i]] + h[t.node[t.next[i]]])
        area = x.lines.L * 0.5 * (mean + mid)
        speed = np.einsum("ki,ki->k", velocity[t.cell[i]], x.lines.n)
        values = {
            "linear": speed * area,
            "element": speed * mean * x.lines.L,
            "issued": issued(env, x, orig),
        }
        for key in ("linear", "element"):
            expected = g.G @ medians(env, h, velocity, key)
            flux = x.operator @ values[key]
            n = len(g.area)
            actual = np.bincount(x.ends[:, 0], flux, minlength=n) - np.bincount(
                x.ends[:, 1], flux, minlength=n
            )
            err = float(np.max(abs(actual - expected)))
            ensure(err < 1e-6, "assignment changes owner net flow")
            errors[key] = max(errors.get(key, 0.0), err)
        frames.append(dict(**values, area=area))
    return {k: np.stack([f[k] for f in frames]) for k in frames[0]}, errors


def tests(g, x, fields):
    region = {}
    covered = x.support.covered
    invalid = np.bincount(x.link, ~covered, minlength=len(x.ends)) > 0
    bad = np.bincount(x.link, ~(g.complete[x.j] & g.complete[x.k]), minlength=len(x.ends)) > 0
    good = ~(invalid | bad)
    gross = {k: (abs(x.operator) @ abs(f.T)).T for k, f in fields.items()}
    signed = {k: (x.operator @ f.T).T for k, f in fields.items()}
    for name, m in g.masks.items():
        site = m[x.ends].all(1)
        use = site & good
        edge = use[x.link]
        if not np.any(edge):
            continue
        supported = fields["area"][:, edge]
        link_area = gross["area"][:, use]
        ref = fields["linear"][:, edge]
        reference = signed["linear"][:, use]
        tests = {}
        for key in ("linear", "element", "issued"):
            value = fields[key][:, edge]
            whole = signed[key][:, use]
            part = gross[key][:, use]
            individual = (value - ref) / supported
            link = (whole - reference) / link_area

            def count(a, b, c):
                return int(np.sum((a * b < 0) & (abs(a) > 0.10 * c) & (abs(b) > 0.10 * c)))

            tests[key] = {
                "gross_m3_s": float(part.sum(1).mean()),
                "link_gross_m3_s": float(abs(whole).sum(1).mean()),
                "local_absolute_loss_pct": float(100 * (1 - abs(whole).sum() / part.sum())),
                "speed_error_m_s": float(np.sqrt(np.average(individual**2, weights=supported))),
                "link_speed_error_m_s": float(np.sqrt(np.average(link**2, weights=link_area))),
                "active_contacts": count(value, ref, supported),
                "active_links": count(whole, reference, link_area),
                "large_changes": int(np.sum(abs(individual) > 0.10 + 0.10 * abs(ref) / supported)),
            }
        region[name] = {
            "all_internal_links": int(site.sum()),
            "complete_links": int(use.sum()),
            "complete_medians": int(edge.sum()),
            "width_m": float(x.lines.L[edge].sum()),
            "metrics": tests,
        }
    return region


def report(env):
    W = overlap(env)
    A = exact_area(env)
    results = {}
    for name in ("length", "wave"):
        G, _ = groups(env, name)
        g = allocate(env, G, W, A)
        q = paths(env, g)
        data, errors = collect(env, g, q)
        results[name] = {
            "links": len(q.ends),
            "medians": len(q.idx),
            "errors_m3_s": errors,
            "covered": int(q.support.covered.sum()),
            "study": tests(g, q, data),
        }
    return results


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(setup(a)))
