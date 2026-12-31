"""Independent geometric attribution and a storage check on the issued meshes."""

import numpy as np
from graph import frame, moments
from operators import divide
from receipts import parser, require, sources

from audit import save, seam, stat


def knot(g, i, parts):
    a = frame(g.join, i)
    b = frame(g.receive, i).flip(g.swap)
    x = moments(a, g.cap[i])
    z = moments(b, g.cap[i])
    floor = g.bay.mesh.depth[g.join.nodes]
    mapped = g.coast.mesh.depth[g.receive.nodes].copy()
    mapped[g.swap] = mapped[g.swap, ::-1]
    require(np.array_equal(floor, mapped) and np.all(a.h > 0) and np.all(b.h > 0), "mixed opening")

    def diff(v):
        return v[:, 1] - v[:, 0]

    def terms(v):
        dv = diff(v.n)
        m = v.L * v.h.mean(1) * v.n.mean(1)
        cov = v.L * diff(floor) * dv / 12
        tide = v.L * diff(v.h - floor) * dv / 12
        return np.stack((m, cov, tide))

    components = terms(a) - terms(b)
    impact = x.net - z.net
    check = float(np.max(abs(impact - components.sum(0))))
    require(check < 1e-6, "inconsistent identity")
    mismatch = np.bincount(parts, weights=impact)
    shift = mismatch / np.bincount(parts, weights=z.area)
    second = z.net + shift[parts] * z.area
    local = x.net - second
    remaining = float(np.max(abs(np.bincount(parts, weights=local))))
    require(remaining < 1e-6, "imperfect section total")
    return {
        "parts": mismatch,
        "net": impact.sum(),
        "contributions": components.sum(1),
        "original": impact,
        "section_only": local,
        "opposed": int((x.net * second < 0).sum()),
        "after": remaining,
        "error": check,
        "shift": float(np.max(abs(shift))),
        "h_a": a.h,
        "u_a": a.n,
        "h_b": b.h,
        "u_b": b.n,
    }


def geometry(c, nodes):
    tri = c.mesh.tri
    p = c.xy[tri]
    d = np.roll(p, -1, axis=1) - p
    area = d[:, 0, 0] * d[:, 1, 1] - d[:, 1, 0] * d[:, 0, 1]
    N = np.sign(area)[:, None, None] * np.stack((d[:, :, 1], -d[:, :, 0]), axis=-1)
    _, key, counts = np.unique(
        np.sort(np.stack((tri, np.roll(tri, -1, axis=1)), axis=2), axis=2).reshape((-1, 2)),
        return_index=True,
        return_counts=True,
        axis=0,
    )
    exterior = key[counts == 1]
    t, j = exterior // 3, exterior % 3
    ends = np.column_stack((tri[t, j], tri[t, (j + 1) % 3]))
    labels = {tuple(sorted(k)) for rows in c.mesh.edges.values() for k in rows}
    exposed = np.array([tuple(sorted(pair)) in labels for pair in ends])
    require((~exposed).sum() == c.walls and len(ends) == c.exterior, "boundary ownership")
    normal = N[t, j]
    ux = c.state[nodes, 0][:, ends]
    uy = c.state[nodes, 1][:, ends]
    un = ux * normal[None, :, 0, None] + uy * normal[None, :, 1, None]
    H = c.state[nodes, 2] + c.mesh.depth
    volume = np.empty(len(H))
    dry = 0
    for k, h in enumerate(H):
        # Exact positive-part volume of an affine depth over one triangle.
        v = h[tri]
        avg = v.mean(1)
        wet = np.sum(v > 0, axis=1)
        mixed = (wet > 0) & (wet < 3)
        if np.any(mixed):
            low, mid, hi = np.sort(v[mixed], axis=1).T
            plus = divide(hi**3, 3 * (hi - low) * (hi - mid))
            correction = divide((-low) ** 3, 3 * (hi - low) * (mid - low))
            avg[mixed] = np.where(mid > 0, avg[mixed] + correction, plus)
        avg[wet == 0] = 0.0
        dry += int(np.sum(mixed))
        volume[k] = (0.5 * abs(area)) @ avg
    return H[:, ends], un, volume, exposed, dry


def integrate(h, n):
    def flux(H, U):
        return H.mean(-1) * U.mean(-1) + (H[..., 1] - H[..., 0]) * (U[..., 1] - U[..., 0]) / 12

    still = flux(h, n)
    middle = flux(0.5 * (h[1:] + h[:-1]), 0.5 * (n[1:] + n[:-1]))
    return (still[1:] + still[:-1] + 4 * middle) / 6, middle - 0.5 * (still[1:] + still[:-1])


def inventory(c, n):
    h, u, volume, exposed, dry = geometry(c, slice(0, n))
    all_flow, _ = integrate(h, u)
    mixed = (np.minimum(h[1:].min(2), h[:-1].min(2)) < 0) & (
        np.maximum(h[1:].max(2), h[:-1].max(2)) > 0
    )
    all_flow[np.maximum(h[1:].max(2), h[:-1].max(2)) <= 0] = 0.0
    good = ~mixed.any(1)
    report = {
        "intervals": n - 1,
        "mixed_triangles": dry,
        "fully_supported": int(good.sum()),
        "mixed_boundary_intervals": int((~good).sum()),
        "storage_change_m3": float(volume[-1] - volume[0]),
    }
    if np.any(good):
        storage = np.diff(volume)[good] / 3600
        wall = all_flow[good][:, ~exposed].sum(1)
        open_flux = all_flow[good][:, exposed].sum(1)
        report.update(
            storage_rate_m3_s=stat(storage),
            outward_open_m3_s=stat(open_flux),
            implied_wall_m3_s=stat(wall),
            residual_m3_s=stat(storage + open_flux + wall),
            no_wall_residual_m3_s=stat(storage + open_flux),
        )
    return report


def summary(g, items):
    def col(k):
        return np.stack([x[k] for x in items])

    mid, bed, level = col("contributions").T
    raw = col("net")
    result = {
        "frames": len(raw),
        "midpoint": stat(mid),
        "bathymetry": stat(bed),
        "surface": stat(level),
        "geometry_plus_level": stat(bed + level),
        "all": stat(raw),
        "identity_error": float(col("error").max()),
        "grouped": stat(col("parts").ravel()),
        "original_face": stat(col("original").ravel()),
        "section_only_face": stat(col("section_only").ravel()),
        "remaining_grouped": float(col("after").max()),
        "section_only_opposed": int(col("opposed").sum()),
        "section_only_shift_max_m_s": float(col("shift").max()),
    }
    if len(items) > 1:
        x, xb = integrate(col("h_a"), col("u_a"))
        y, yb = integrate(col("h_b"), col("u_b"))
        q = (x - y) * g.join.L
        left = (xb - yb) * g.join.L
        result.update(
            interval_net_m3_s=stat(q.sum(1)),
            interval_signed_m3=float(q.sum() * 3600),
            naive_midtime_net_m3_s=stat(left.sum(1)),
            naive_midtime_face_m3_s=stat(left.ravel()),
            naive_interval_signed_m3=float(left.sum() * 2400),
        )
    return result


def run(g, limit=None):
    _, parts = seam(g.bay.mesh, g.coast.mesh, 15000.0)
    require(len(np.unique(parts)) == 6, "unexpected section count")
    items = [knot(g, i, parts) for i in range(len(g.clock[:limit]))]
    native = int(g.nsource[:limit].sum())
    groups = {"all": items, "native": items[:native], "continued": items[native:]}
    out = {k: summary(g, v) for k, v in groups.items() if v}
    out["storage"] = {c.key: inventory(c, len(items)) for c in (g.bay, g.coast)}
    return out


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {key: run(g, a.limit) for key, g in sources(a)})
