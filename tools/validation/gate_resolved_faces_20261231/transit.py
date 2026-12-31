"""Flow shape, compass sensitivity and pressure recirculation within supported cells."""

import itertools
from types import SimpleNamespace

import numpy as np
from acquire import SUPPORT, ensure
from audit import save, stat
from pyproj import Geod
from receipt_grid import origin, parser, step, verify
from resolved import basis, faces, gate_height, score
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from support_grid import build


def frames(a, data):
    out = []
    for lead in SUPPORT:
        r = step(a, data, lead)
        ensure(
            r.nodes.all() and r.cells.all() and np.all(r.level + data.fine.bed > 0), "nonwet sample"
        )
        velocity = np.column_stack([data.sigma @ x for x in (r.u, r.v)])
        current = np.column_stack([r.coarsened[k] for k in ("u", "v")])
        out.append(
            SimpleNamespace(
                z=r.level,
                stage=r.coarsened["level"],
                velocity=velocity,
                current=current,
                time=r.time,
            )
        )
    return out


def quadrature(cases):
    for left, right in itertools.pairwise(cases):
        ensure(right.time - left.time == 3600, "time gap")
        yield left
        yield SimpleNamespace(**{k: (getattr(left, k) + getattr(right, k)) / 2 for k in vars(left)})
    yield cases[-1]


def aperture(data, s, o, r):
    height = data.fine.bed + r.z
    depth = np.einsum("ki,ki->k", height[s.nodes], 0.5 * (s.a + s.b))
    return np.bincount(s.edge, s.L * depth, minlength=len(o.L))


def difference(q, q0, area):
    on = abs(q0) > 0.10 * area
    return {
        "signed_m3_s": stat(q),
        "difference_m3_s": stat(q - q0),
        "ebb_max_m3_s": float(q.max()),
        "flood_min_m3_s": float(q.min()),
        "peak_ebb_difference_m3_s": float(q.max() - q0.max()),
        "peak_flood_difference_m3_s": float(q.min() - q0.min()),
        "opposite_hours": int(np.sum(q * q0 < 0)),
        "active_opposite_hours": int(np.sum((q * q0 < 0) & on)),
        "hour_to_hour_reversals": int(np.sum(q[1:] * q[:-1] < 0)),
    }


def diagnostics(table, area, o, valid, data, storage, reference="direct"):
    out = {}
    for key, values in table.items():
        section = {}
        for edge in (None, *np.flatnonzero(o.gate)):
            mask = o.gate if edge is None else np.arange(len(o.gate)) == edge

            def outward(r, mask=mask):
                return r[::2, mask] @ o.sign[mask]

            name = "total" if edge is None else f"edge_{edge}"
            section[name] = difference(
                outward(values), outward(table[reference]), area[::2, mask].sum(1)
            )
        simpson = (values[:-1:2] + 4 * values[1::2] + values[2::2]) / 6
        out[key] = {
            "section": section,
            "water": score((o.B @ simpson.T).T + storage, o, valid, data),
        }
    return out


def metrics(q, base, area, o, active):
    d = q - base
    mask = active & np.any(abs(d) > 1e-8, axis=0)
    before = base[:, mask] / area[:, mask]
    after = q[:, mask] / area[:, mask]
    delta = after - before
    return {
        "changed": int(mask.sum()),
        "speed_increment_m_s": stat(delta.ravel()),
        "max_abs_change_m_s": float(np.max(abs(delta))),
        "opposite": int(np.sum(before * after < 0)),
        "active_opposite": int(np.sum((before * after < 0) & (abs(before) > 0.10))),
        "newly_active_reversal": int(np.sum((before * after < 0) & (abs(after) > 0.10))),
        "peak_before_m_s": float(np.max(abs(before))),
        "peak_after_m_s": float(np.max(abs(after))),
        "divergence_error_m3_s": float(np.max(abs(o.B @ d.T))),
    }


def circuit(o, valid, deep):
    ensure(np.all(np.isfinite(o.area)) and np.min(o.area) > 0, "bad plan area")
    inner = (o.degree == 2) & ((abs(o.B).T @ valid.astype(float)) == 2)
    gate = np.flatnonzero(o.gate & inner)
    route = inner & ~o.gate
    B = o.B[:, route].tocsr()
    _, label = connected_components(B @ B.T, directed=False)

    def ends(edge):
        return tuple(sorted(label[o.B[:, edge].nonzero()[0]]))

    ensure(len(gate) >= 2 and np.all(inner[deep]), "no supported pair")
    middle = np.flatnonzero(deep)[0]
    common = ends(middle)
    ensure(len(set(common)) == 2, "invalid partition")
    back = np.array([i for i in gate if i != middle and ends(i) == common], int)
    ensure(len(back) > 0, "no supported return path")
    use = np.isin(label, common)
    centres = o.triangles.mean(1)
    distance = np.linalg.norm(B.T @ centres, axis=1)
    ensure(np.min(distance) > 0, "degenerate centres")
    free = use.copy()
    for side in common:
        free[np.flatnonzero(label == side)[0]] = False
    return SimpleNamespace(
        route=route,
        free=free,
        B=B[free, :],
        inner=inner,
        distance=distance,
        back=back,
        middle=middle,
        components=[int(np.sum(label == s)) for s in common],
    )


def match(q0, q1, area, o, c):
    ensure(np.all(area[c.inner] > 0), "missing aperture")
    delta = np.zeros_like(q0)
    i = c.middle
    delta[i] = q1[i] - q0[i]
    # This change keeps the net discharge exactly fixed. Unsupported neighbors
    # are excluded from both the Gate backflow and the pressure graph.
    delta[c.back] = -delta[i] * o.sign[i] * o.sign[c.back] * area[c.back] / area[c.back].sum()
    k = area[c.route] / c.distance
    rhs = -(o.B @ delta)[c.free]
    solve = c.B @ sparse.diags(k) @ c.B.T
    p = spsolve(solve, rhs, permc_spec="MMD_AT_PLUS_A")
    delta[c.route] = k * (c.B.T @ p)
    ensure(np.max(abs(o.B @ delta)) < 1e-6, "local divergence transfer")
    ensure(
        abs(o.sign[o.gate] @ delta[o.gate]) < 1e-7 and np.all(delta[~c.inner] == 0), "nonlocal edit"
    )
    return q0 + delta


def compass(data, o):
    lon = data.mesh.lon[o.nodes]
    lat = data.mesh.lat[o.nodes]
    f, b, _ = Geod(ellps="WGS84").inv(lon[:, 0], lat[:, 0], lon[:, 1], lat[:, 1])
    # The reverse bearing points backwards. Average on the unit circle.
    az = np.angle(np.exp(1j * np.deg2rad(f)) - np.exp(1j * np.deg2rad(b)))
    n = np.column_stack((np.cos(az), -np.sin(az)))
    ensure(np.min(np.sum(n * o.n, axis=1)) > 0.99, "bearing disagreement")
    return SimpleNamespace(**{**vars(o), "n": n})


def stack(rows):
    return {k: np.stack([r[k] for r in rows]) for k in rows[0]}


def test(a, data):
    o, s, v, valid = build(data.mesh, data.fine)
    _, deep = gate_height(data, o, s)
    c = circuit(o, valid, deep)
    rotated = compass(data, o)
    proj = basis(data)
    cases = frames(a, data)
    storage = np.stack([v.matrix @ (y.z - x.z) / 3600 for x, y in itertools.pairwise(cases)])
    area = np.stack([aperture(data, s, o, r) for r in quadrature(cases)])
    rows = stack([faces(data, o, s, proj, r, r, 0.0) for r in quadrature(cases)])
    variant = stack([faces(data, rotated, s, proj, r, r, 0.0) for r in quadrature(cases)])
    base, control = rows["fine_nodes"], rows["direct"]
    rows["overwrite"] = np.where(o.gate, control, base)
    rows["circuit"] = np.stack(
        [match(x, y, z, o, c) for x, y, z in zip(base, control, area, strict=True)]
    )
    ensure(np.max(abs(rows["circuit"][:, deep] - control[:, deep])) < 1e-7, "central discharge")
    free = {
        k: metrics(rows["circuit"][keep], base[keep], area[keep], o, mask)
        for k, mask, keep in [
            ("all_steps", c.inner, slice(None)),
            ("hourly", c.inner, slice(0, None, 2)),
            ("outside_gate_hourly", c.route, slice(0, None, 2)),
        ]
    }
    report = diagnostics(rows, area, o, valid, data, storage)
    on_compass = diagnostics(variant, area, o, valid, data, storage)
    orientation = {
        name: stat(((values[:, o.gate] - rows[name][:, o.gate]) @ o.sign[o.gate])[::2])
        for name, values in variant.items()
    }
    return {
        "planar": report,
        "compass": on_compass,
        "axis_net_change_m3_s": orientation,
        "components": c.components,
        "middle": int(c.middle),
        "return_faces": c.back.tolist(),
        "circulation": free,
    }


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
