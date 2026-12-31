"""Pre-extension attribution to the already remapped carrier and physical depth support."""

import numpy as np
from fdmr_plugins.fvcom.mesh import Coarse, element_mean
from lifting import cross, dot, rotate
from native import issued_inputs
from receipts import parser, require, sources

from audit import Edition, save, utc


def geometry(c):
    p = c.xy[c.mesh.tri]
    edge = np.roll(p, -1, axis=1) - p
    signed = cross(edge[:, 0], edge[:, 1])
    normal = np.sign(signed)[:, None, None] * rotate(edge)
    area = abs(signed) / 2
    grad = -normal[:, [1, 2, 0]] / abs(signed)[:, None, None]
    return area, normal, grad


def balance(c, s, bed):
    tri = c.mesh.tri
    area, normal, grad = geometry(c)

    def rate(item):
        u = item[:2].T[tri]
        h = (bed + item[2])[tri]
        vel = u.mean(1)
        depth = h.mean(1)
        vx = dot(grad, u).sum(1)
        dh = (grad * h[:, :, None]).sum(1)
        divergence = area * (dot(dh, vel) + depth * vx)
        a = dot(normal, u)
        b = dot(normal, np.roll(u, -1, axis=1))
        edge = (a + b) * 0.5 * (h + np.roll(h, -1, axis=1)) * 0.5 + (b - a) * (
            np.roll(h, -1, axis=1) - h
        ) / 12
        return edge.sum(1), divergence, h.min(1), depth

    x, v, h, d = rate(s[0])
    residual = []
    supported = []
    max_error = 0.0
    for i, item in enumerate(s[1:]):
        y, w, k, e = rate(item)
        m, b, _, _ = rate(0.5 * (item + s[i]))
        flux = (x + 4 * m + y) / 6
        max_error = max(max_error, float(np.max(abs(flux - (v + 4 * b + w) / 6))))
        residual.append(flux + (e - d) * area / 3600)
        supported.append((h > 0) & (k > 0))
        x, v, h, d = y, w, k, e
    require(max_error < 1e-6, "divergence check")
    return np.stack(residual), np.stack(supported), max_error


def scores(v, area, mask):
    count = int(mask.sum())
    require(count > 0, "no overlap")
    weight = np.sum(mask * area)
    selected = np.where(mask, v, 0)
    return {
        "cell_intervals": count,
        "depth_residual_m_h": float(3600 * np.sqrt(np.sum(selected**2 / area) / weight)),
        "face_budget_rms_m3_s": float(np.sqrt(np.sum(selected**2) / count)),
        "net_rms_m3_s": float(np.sqrt(np.mean(selected.sum(1) ** 2))),
    }


def run(g, a):
    c = g.bay
    info, nodes = issued_inputs(a.data, a.geom, Edition(a.first / "versions/ours"))
    clocks = g.clock[g.nsource]
    require(len(clocks) == 45, "unsupported timing")
    raw = []
    for t in clocks:
        key = utc(t).replace("-", "").replace(":", "")[:13] + "Z.npz"
        require(key in info["files"], "unregistered source")
        with np.load(a.data / key, allow_pickle=False) as f:
            raw.append(np.stack([f[k][nodes] for k in ("u", "v", "level")]))
    raw = np.asarray(raw, float)
    issued = c.state[g.nsource]
    require(np.isfinite(raw).all(), "nonfinite field")
    grid = Coarse.load(a.geom / "mesh.npz")
    elements = element_mean(grid, grid.el_depth)
    depths = {
        "stored": c.mesh.depth,
        "patch": grid.depth[nodes],
        "point": grid.node_depth[nodes],
        "element": elements[nodes],
    }
    require(all(np.isfinite(x).all() for x in depths.values()), "unsupported depth")
    area, _, _ = geometry(c)
    cases = {"issued": (issued, depths["stored"]), **{name: (raw, z) for name, z in depths.items()}}
    measurements = {k: balance(c, *pair) for k, pair in cases.items()}
    common = np.logical_and.reduce([m[1] for m in measurements.values()])
    gate = np.zeros(c.count, dtype=bool)
    b = g.parts[0]
    crossing = g.inside[b.owner] != g.inside[b.neighbor]
    gate[b.owner[crossing]] = True
    gate[b.neighbor[crossing]] = True
    single = np.arange(c.count) == 9820
    groups = {"exterior": ~g.inside, "interior": g.inside, "gate": gate, "selected": single}
    data = {
        k: {name: scores(v, area, common & mask) for name, mask in groups.items()}
        for k, (v, _, _) in measurements.items()
    }
    dv = np.hypot(*(issued[:, :2] - raw[:, :2]).transpose(1, 0, 2))
    change = {}
    for name, mask in groups.items():
        local = np.unique(c.mesh.tri[mask])
        diff = dv[:, local]
        change[name] = {
            "speed_rms_m_s": float(np.sqrt(np.mean(diff**2))),
            "peak_m_s": float(diff.max()),
            "level_change_max": float(np.max(abs(issued[:, 2, local] - raw[:, 2, local]))),
        }
    selection = c.mesh.tri[9820]
    geom = Edition(a.first / "versions/ours").geometry["bay"]
    marker = {
        "id": 9820,
        "lonlat": [[geom["lon"][i], geom["lat"][i]] for i in selection],
        "gate": bool(gate[9820]),
        "area_m2": float(area[9820]),
        "depths": {k: v[selection].tolist() for k, v in depths.items()},
    }
    return {
        "issue": g.info["issue"],
        "start": utc(clocks[0]),
        "stop": utc(clocks[-1]),
        "intervals": len(clocks) - 1,
        "withheld": int(common.size - common.sum()),
        "max_identity_error": max(m[2] for m in measurements.values()),
        "nearest_assignments": int(np.sum(grid.el_near[nodes] >= 0)),
        "marker": marker,
        "changes": change,
        "checks": data,
    }


if __name__ == "__main__":
    a = parser().parse_args()
    a.cycle = "second"
    save(a.output, {key: run(g, a) for key, g in sources(a)})
