"""Compare storage and signed flow on one common union of pressure volumes."""

import numpy as np
from acquire import ensure
from audit import save
from bounds import shape, traces
from check_bounds import projected
from corridor_flux import divergence, setup, simpson
from corridor_inputs import depth_groups, parser
from dual import recover
from dual_geometry import allocate, exact_area, groups, overlap
from regional_check import rate
from transit import quadrature


def published(env, W, h, u):
    tri = env.data.mesh.tri
    xy = env.o.triangles
    inverse = np.linalg.inv(xy[:, 1:] - xy[:, 0, None])
    H = h[tri]
    U = u[tri]
    dh = np.einsum("tjk,tk->tj", inverse, H[:, 1:] - H[:, 0, None])
    du = np.einsum("tjk,tki->tji", inverse, U[:, 1:] - U[:, 0, None])
    values = H * np.trace(du, axis1=1, axis2=2)[:, None] + np.einsum("tki,ti->tk", U, dh)
    result = W @ values.ravel()
    reference = divergence(env, h, u)
    ensure(abs(result.sum() - reference.sum()) < 1e-4, "issued footprint divergence")
    return result


def medians(env, h, u, mode):
    t = env.t
    height = h[t.node]
    mean = h[t.p].mean(1)[t.cell]
    mid = 0.5 * (height + height[t.next])
    z = mean if mode == "element" else 0.5 * (mean + mid)
    inner = z * np.einsum("ki,ki->k", u[t.cell], t.median)
    own = np.bincount(t.node, inner)
    other = np.bincount(t.node[t.next], inner)
    ensure(abs(own.sum() - other.sum()) < 1e-6, "internal cancellation")
    return own - other


def exterior(env, h, u):
    t = env.t

    def gate(pick):
        i = np.flatnonzero(pick)
        k = t.next[i]
        speed = np.einsum("ki,ki->k", u[t.cell[i]], t.outward[i])
        q = 0.5 * (h[t.node[i]] + h[t.node[k]])
        result = np.zeros(len(t.degree))
        for j in (i, k):
            half = 0.5 * (q + h[t.node[j]])
            result += np.bincount(t.node[j], half * speed, minlength=len(result))
        return result

    b = env.shore
    groups = {key: gate(getattr(b, key)) for key in ("bank", "sea", "upstream")}
    ensure(np.max(abs(sum(groups.values()) - gate(~t.shared))) < 1e-6, "unassigned exterior")
    return groups


def sample(env, W, case):
    r = projected(case, env.c, env.z)
    t = env.t
    h = env.data.fine.bed + r.z
    u = r.velocity
    gates = exterior(env, h, u)
    endpoints = gates["sea"] + gates["upstream"]
    out = dict(issued=published(env, W, env.published_bed + r.level, r.released), **gates)
    error = {}
    for mode in ("linear", "element"):
        interior = medians(env, h, u, mode)
        out[mode] = endpoints + gates["bank"] + interior
        out[mode + "_closed"] = endpoints + interior
        for closed in (False, True):
            key = mode + ("_closed" if closed else "")
            r0 = recover(t, h, u, mode, env.shore.bank if closed else None)
            limited, _ = shape(t, r0, traces(t, h, u), "limiter")
            before = np.bincount(t.node, r0.target)
            after = np.bincount(t.node, limited.target)
            error[key] = float(max(abs(out[key] - before).max(), abs(after - before).max()))
            ensure(error[key] < 1e-6, "changed pressure volume")
    return out, error


def time_series(env, W, A):
    sample_rows = []
    maximum = {}
    for test in quadrature(env.cases):
        row, errors = sample(env, W, test)
        for k, v in errors.items():
            maximum[k] = max(maximum.get(k, 0.0), v)
        sample_rows.append(row)
    fields = {k: simpson(np.stack([r[k] for r in sample_rows])) for k in sample_rows[0]}
    z = np.stack([r.z for r in env.cases])
    exact = (A @ np.diff(z, axis=0).T).T / 3600
    vertex = np.diff(z, axis=0) * env.t.dual_area / 3600
    issued = np.stack([r.level[env.data.mesh.tri].ravel() for r in env.cases])
    raw = (W @ np.diff(issued, axis=0).T).T / 3600
    out = {
        k: fields[k] + exact
        for k in ("issued", "linear", "linear_closed", "element", "element_closed")
    }
    out.update(
        {
            k + "_vertex": fields[k] + vertex
            for k in ("linear", "linear_closed", "element", "element_closed")
        }
    )
    out["issued_own_level"] = fields["issued"] + raw
    out["stage"] = exact
    exterior = {
        k: {
            "signed_mean_m3_s": float(fields[k].sum(1).mean()),
            "rms_m3_s": float(np.sqrt(np.mean(fields[k].sum(1) ** 2))),
        }
        for k in ("sea", "upstream", "bank")
    }
    return out, maximum, exterior


def scores(env, G, W, A, all_flows):
    g = allocate(env, G, W, A)
    values = {k: (G @ x.T).T for k, x in all_flows.items()}

    def summarize(mask, all_wet):
        if not mask.any():
            return None
        r = {}
        for name, x in values.items():
            if all_wet and name.startswith("issued"):
                continue
            r[name] = rate(x[:, mask], g.area[mask])
        return r

    detail = {}
    for name, m in g.masks.items():
        tests = {}
        for label, band in depth_groups(g.depth).items():
            use = m & band
            select = use & g.complete
            if label == "over_1_6":
                continue
            pair = {
                k: {
                    "net_mean_m3_s": float(x[:, select].sum(1).mean()),
                    "rms_m3_s": float(np.sqrt(np.mean(x[:, select].sum(1) ** 2))),
                }
                for k, x in values.items()
                if k in ("issued", "linear", "linear_closed", "element", "element_closed")
            }
            tests[label] = {
                "supported": int(select.sum()),
                "common": summarize(select, False),
                "all_source": summarize(use, True),
                "interior": summarize(select & ~g.boundary, False),
                "exterior": summarize(select & g.boundary, False),
                "net": pair if label == "all" else {},
            }
        detail[name] = tests
    return detail


def report(env):
    W = overlap(env)
    A = exact_area(env)
    values, errors, gates = time_series(env, W, A)
    runs = {
        name: scores(env, groups(env, name)[0], W, A, values)
        for name in ("original", "length", "wave")
    }
    return {"intervals": 13, "identity": errors, "unmodified_boundaries": gates, "runs": runs}


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, report(setup(a)))
