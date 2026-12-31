"""Four independent layer stacks and their common-depth limits."""

import h5py
import numpy as np
from acquire import FIRST, PROPERTIES, ensure, name
from audit import save, stat
from depth_check import samples
from dual import integrator, topology
from joint import cap_report, evaluate, make_limits, variants
from receipt_grid import origin, parser, step, verify
from resolved import gate_height
from speed import convention
from support_grid import build


def measured_geometry(r, data, p, vel, o, t):
    # Each segment is already cut at a median crossing. Its integrated
    # projected velocity uses affine depth and the raw element velocity.
    y = p.piece
    x = t.cell[y.sector]
    normal = o.n[y.edge] * o.sign[y.edge, None]
    speed = np.einsum("eki,ki->ek", vel[:, x, :], normal)
    h = data.fine.bed + r.level
    area = y.length * np.sum(p.w * h[p.node], axis=1)
    values = {k: np.einsum("ski,ki->sk", v[:, p.node], p.w) for k, v in r.quality.items()}
    return speed * area, area, values


def original_tracers(r, data, vel, s, o, mask):
    use = mask[s.edge]
    a, b = s.a[use], s.b[use]
    tri = s.nodes[use]
    L = s.L[use]
    n = o.n[s.edge[use]] * o.sign[s.edge[use], None]
    height = data.fine.bed + r.level
    h = np.einsum("ki,ki->k", height[tri], (a + b) / 2)
    dh = np.einsum("ki,ki->k", height[tri], b - a)
    u = np.einsum("eki,ki->ek", vel[:, s.cell[use], :], n)
    out = {}
    for field, values in r.quality.items():
        dc = np.einsum("ski,ki->sk", values[:, tri], b - a)
        c = np.einsum("ski,ki->sk", values[:, tri], (a + b) / 2)
        moment = h * c + dh * dc / 12
        out[field] = {
            "full": float(np.sum(data.sigma[:, None] * u * moment * L)),
            "average": float(np.sum(data.sigma[:, None] * moment * L) / np.sum(h * L)),
            "covariance": float(np.sum(data.sigma[:, None] * (u - data.sigma @ u) * moment * L)),
        }
    return out


def raw_faces(h, s, o, vel):
    depth = np.einsum("ki,ki->k", h[s.nodes], 0.5 * (s.a + s.b))
    water = depth * s.L
    area = np.bincount(s.edge, water, minlength=len(o.L))
    direct = []
    for u in vel:
        normal = np.einsum("ki,ki->k", u[s.cell], o.n[s.edge])
        direct.append(np.bincount(s.edge, water * normal, minlength=len(o.L)))
    return area, np.stack(direct)


def summary(profile, area, weights, tracers, reference, original):
    speed = profile / area
    raw = reference / area
    d = weights[:, None]
    delta = float(np.sum(d * (profile - reference)))
    properties = {}
    for field, observed in original.items():
        actual = float(np.sum(d * profile * tracers[field]))
        error = actual - observed["full"]
        water = delta * observed["average"]
        covariance = float(np.sum(d * (profile - weights @ profile) * tracers[field]))
        properties[field] = {
            "source": observed["full"],
            "source_covariance": observed["covariance"],
            "flux": actual,
            "flux_difference": error,
            "volume_component": water,
            "property_component": error - water,
            "covariance": covariance,
        }

    def rms(value):
        return float(np.sqrt(np.average(value**2, weights=area)))

    return {
        "water_m3_s": float(np.sum(d * profile)),
        "delta_m3_s": delta,
        "gross_m3_s": float(abs(d * profile).sum()),
        "source_gross_m3_s": float(abs(d * reference).sum()),
        "gross_loss_m3_s": float(abs(d * profile).sum() - abs(weights @ profile).sum()),
        "surface_bed_rms_m_s": rms(speed[0] - speed[-1]),
        "shear_error_rms_m_s": rms((speed[0] - speed[-1]) - (raw[0] - raw[-1])),
        "tracer": properties,
    }


def compare(data, a, t, o, s, r, p, op, c, z, deep):
    h = data.fine.bed + r.level
    u = r.u.astype(float)
    v = r.v.astype(float)
    vel = np.stack((u * c - v * z, u * z + v * c), axis=-1)
    area, reference = raw_faces(h, s, o, vel)
    raw, cross, properties = measured_geometry(r, data, p, vel, o, t)
    sigma = data.sigma
    x = make_limits(t, h, vel, sigma)
    result = {}
    groups = {"all": o.gate, "deep": deep, "shoulders": o.gate & ~deep}
    sources = {k: original_tracers(r, data, vel, s, o, m) for k, m in groups.items()}
    for key, q, target in variants(x):
        profile, stats = evaluate(t, h, vel, x, op, p, q, target, reference, o, area)
        section = {}
        for label, mask in groups.items():
            use = mask[p.piece.edge]
            ref = raw[:, use]
            fields = {k: field[:, use] for k, field in properties.items()}
            ensure(
                np.max(abs(ref.sum(1) - reference[:, mask] @ o.sign[mask])) < 1e-6,
                "reference disagreement",
            )
            section[label] = summary(
                profile[:, use], cross[use], sigma, fields, ref, sources[label]
            )
        result[key] = {"checks": stats, "section": section}
    return {"lead": r.lead, "feasibility": cap_report(x), "results": result}


def reduction(rows):
    methods = sorted(set().union(*(r["results"] for r in rows)))
    report = {}
    for key in methods:
        items = [row["results"][key] for row in rows if key in row["results"]]
        checks = {}
        for metric in items[0]["checks"]:
            values = [row["checks"][metric] for row in items]
            checks[metric] = max(values) if metric.endswith("m3_s") else sum(values)
        groups = {}
        for group in items[0]["section"]:
            direct = [row["section"][group] for row in items]
            amounts = {
                k: stat(np.array([r[k] for r in direct])) for k in direct[0] if k != "tracer"
            }
            for field in direct[0]["tracer"]:
                amounts[field] = {
                    k: stat(np.array([r["tracer"][field][k] for r in direct]))
                    for k in direct[0]["tracer"][field]
                }
            groups[group] = amounts
        report[key] = {"samples": len(items), "checks": checks, "groups": groups}
    return report


def test(a, data):
    o, s, _v, _valid = build(data.mesh, data.fine)
    o.covered = s.covered
    _, deep = gate_height(data, o, s)
    t = topology(data.fine)
    _, c, z = convention(a, t)
    op = integrator(s, t, o)
    p = samples(data, t, o, s)
    first = step(a, data, FIRST)
    with h5py.File(a.raw / name(FIRST)) as ds:
        for k, m in (
            ("u", first.u),
            ("v", first.v),
            ("zeta", first.level),
            ("temp", first.quality["temperature"]),
            ("salinity", first.quality["salinity"]),
            ("wet_nodes", first.nodes),
            ("wet_cells", first.cells),
        ):
            ensure(np.array_equal(ds[k][0], m), "raw first-frame mismatch " + k)
    rows = [compare(data, a, t, o, s, step(a, data, k), p, op, c, z, deep) for k in PROPERTIES]
    return {
        "first_frame_match": True,
        "limits": [dict(lead=r["lead"], **r["feasibility"]) for r in rows],
        "methods": reduction(rows),
    }


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
