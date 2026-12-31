"""A whole-domain check using the volume form of the divergence theorem."""

import numpy as np
from attribution import geometry, integrate
from lifting import cross, dot, rotate
from receipts import parser, require, sources

from audit import save, stat


def integrate_cells(c, n):
    tri = c.mesh.tri
    xy = c.xy[tri]
    d = np.roll(xy, -1, axis=1) - xy
    signed = cross(d[:, 0], d[:, 1])
    area = abs(signed) / 2
    grad = -rotate(d[:, [1, 2, 0]]) / signed[:, None, None]

    def rates(state):
        u = state[:2].T[tri]
        h = (state[2] + c.mesh.depth)[tri]
        require(np.min(h) > 0, "mixed coastal interval")
        dh = (grad * h[:, :, None]).sum(1)
        div = dot(grad, u).sum(1)
        flux = area * (dot(dh, u.mean(1)) + h.mean(1) * div)
        return flux, h.mean(1) * area, h.max(1)

    residual = []
    depth = []
    left = c.state[0]
    x, v, h = rates(left)
    for right in c.state[1:n]:
        y, w, j = rates(right)
        mid, *_ = rates(0.5 * (left + right))
        residual.append((x + 4 * mid + y) / 6 + (w - v) / 3600)
        depth.append(np.maximum(h, j))
        left, x, v, h = right, y, w, j
    return area, np.stack(residual), np.stack(depth)


def scores(area, mask, volume):
    total = mask @ area
    require(np.all(total > 0), "empty zone")
    mass = np.where(mask, volume, 0.0)
    local = np.sqrt(np.sum(mass**2 / area) / np.sum(total)) * 3600
    return {
        "cell_intervals": int(mask.sum()),
        "mean_area_km2": float(total.mean() / 1e6),
        "signed_m3_s": stat(mass.sum(1)),
        "area_weighted_depth_rms_m_h": float(local),
    }


def run(g, limit=None):
    c = g.coast
    cap = 100.0
    n = len(g.clock[:limit])
    a, v, d = integrate_cells(c, n)
    h, u, storage, _, dry = geometry(c, slice(0, n))
    flux, _ = integrate(h, u)
    error = float(abs(v.sum(1) - flux.sum(1) - np.diff(storage) / 3600).max())
    require(not dry and error < 1e-5, "different bulk inventory")
    base = c.mesh.depth
    shelf = (base[c.mesh.tri].max(1) < cap) & (d < cap)
    touching = np.zeros(len(a), bool)
    touching[g.receive.owner - c.offset] = True
    seam = base[g.receive.nodes]
    require(shelf[:, touching].all() and base.max() == cap, "unsupported join")
    groups = {
        "shelf": shelf,
        "deep_or_uncertain": ~shelf,
        "adjacent": shelf & touching,
        "combined": np.ones_like(shelf),
    }
    source = g.nsource[1:n]
    periods = {"all": np.ones_like(source), "native": source, "continued": ~source}
    report = {
        "nodes": len(base),
        "at_cap": int((base == cap).sum()),
        "min_join_bed_m": float(seam.min()),
        "max_join_bed_m": float(seam.max()),
        "area_identity_max_m3_s": error,
    }
    for name, region in groups.items():
        report[name] = {
            key: scores(a, region[keep], v[keep]) for key, keep in periods.items() if keep.any()
        }
    return report


if __name__ == "__main__":
    args = parser().parse_args()
    save(args.output, {name: run(g, args.limit) for name, g in sources(args)})
