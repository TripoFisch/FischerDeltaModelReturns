"""Check local velocities and whether the source axes and control areas match."""

import itertools
from types import SimpleNamespace

import h5py
import numpy as np
from acquire import FIRST, ensure, name
from audit import save, stat
from dual import flux, integrator, recover, topology
from pyproj import Proj, Transformer
from receipt_grid import origin, parser, verify
from resolved import basis, faces
from support_grid import build
from transit import aperture, diagnostics, frames, quadrature, stack


class Local:
    """Pointwise velocity error diagnostics, accumulating without storing full grids."""

    def __init__(self):
        self.n = self.opposed = self.active = self.large = self.paired = self.bad = 0
        self.square = self.weight = self.volume = self.maximum = self.peak = 0.0
        self.worst = None

    def add(self, delta, source, area, which, hour, mate=None):
        before = source / area
        change = delta / area
        after = before + change
        ensure(np.isfinite(change).all() and np.min(area) > 0, "unsupported velocity comparison")
        self.n += len(change)
        self.square += float(change @ change)
        self.weight += float(area @ (change**2))
        self.volume += float(area.sum())
        opposed = before * after < 0
        active = opposed & (abs(before) > 0.1) & (abs(after) > 0.1)
        self.opposed += int(np.sum(opposed))
        self.active += int(np.sum(active))
        self.large += int(np.sum(abs(change) > 0.1 + 0.1 * abs(before)))
        if mate is not None:
            other = mate / area
            agree = (before * other > 0) & (abs(before) > 0.1) & (abs(other) > 0.1)
            self.paired += int(np.sum(agree))
            self.bad += int(np.sum(agree & active))
        i = np.argmax(abs(change))
        if abs(change[i]) > self.maximum:
            self.maximum = float(abs(change[i]))
            self.worst = {
                "sample": hour,
                "index": int(which[i]),
                "before_m_s": float(before[i]),
                "after_m_s": float(after[i]),
                "area_m2": float(area[i]),
            }
        self.peak = max(self.peak, float(abs(after).max()))

    def result(self):
        return {
            "samples": self.n,
            "opposite": self.opposed,
            "active_opposite": self.active,
            "material_changes": self.large,
            "agreed_pairs": self.paired,
            "active_opposite_when_agreed": self.bad,
            "max_speed_m_s": self.peak,
            "maximum_change_m_s": self.maximum,
            "at": self.worst,
            "rms_m_s": float(np.sqrt(self.square / self.n)),
            "area_rms_m_s": float(np.sqrt(self.weight / self.volume)),
        }


def convention(a, t):
    with h5py.File(a.raw / name(FIRST)) as ds:
        ensure(ds.attrs["CoordinateProjection"] == b"init=nad83:402", "unidentified map projection")
        art1, art2 = (ds[key][:].astype(float) for key in ["art1", "art2"])
        ensure(
            ds["art1"].attrs["long_name"] == b"Area of Node-Base Control volume"
            and ds["art2"].attrs["long_name"] == b"Area of elements around a node",
            "unknown support",
        )
        ensure(
            art1.shape == art2.shape == t.dual_area.shape and np.all(art1 > 0) and np.all(art2 > 0),
            "areas",
        )
        ensure(
            np.all(ds["siglev"][:] == ds["siglev"][:, 0][:, None])
            and np.all(ds["siglay"][:] == ds["siglay"][:, 0][:, None]),
            "variation by location",
        )
        # Independently verify the NAD83 California Zone 2 convention on all nodes
        # and the orientation with a finite northward displacement at all centroids.
        tr = Transformer.from_crs(4269, 26942, always_xy=True)
        lon, lat = (ds[k][:].astype(float) for k in ["lon", "lat"])
        x, y = tr.transform(lon, lat)
        error = np.hypot(x - ds["x"][:], y - ds["y"][:])
        ensure(np.max(error) < 0.10, "unsupported area projection")
        lon, lat = (ds[k][:].astype(float) for k in ["lonc", "latc"])
        x, y = tr.transform(lon, lat)
        xn, yn = tr.transform(lon, lat + 0.0001)
        angles = Proj(26942).get_factors(lon, lat).meridian_convergence
        angle = np.deg2rad(angles)
        orientation = angle - np.arctan2(x - xn, yn - y)
        ensure(np.max(abs(orientation)) < 1e-6, "axis rotation sign")
    support = {
        "dual_over_source_area": stat(t.dual_area / art1),
        "incident_over_source_area": stat(3 * t.dual_area / art2),
        "art2_over_triple_art1": stat(art2 / (3 * art1)),
        "planar_area_m2": float(t.dual_area.sum()),
        "reported_area_m2": float(art1.sum()),
        "node_coordinate_error_m": stat(error),
        "axis_degree": stat(angles),
        "axis_error_radian": stat(orientation),
        "epsg": 26942,
        "common_layers": True,
    }
    return support, np.cos(angle), np.sin(angle)


def compare_traces(report, t, q, r, height, index):
    shared = np.flatnonzero(t.shared)
    # Two original traces for the very same interior half edge, both pointed
    # in the outgoing direction of this sector. Each half edge occurs once.
    area = np.linalg.norm(t.outward[shared], axis=1) * (
        0.75 * height[t.node[shared]] + 0.25 * height[t.node[t.next[shared]]]
    )
    self_velocity = r.velocity[t.cell[shared]]
    mate_velocity = r.velocity[t.cell[t.next_star[shared]]]
    own = (
        np.einsum("ki,ki->k", self_velocity, t.outward[shared])
        * area
        / np.linalg.norm(t.outward[shared], axis=1)
    )
    other = (
        np.einsum("ki,ki->k", mate_velocity, t.outward[shared])
        * area
        / np.linalg.norm(t.outward[shared], axis=1)
    )
    for label, trace in (("first", own), ("second", other), ("mean", (own + other) / 2)):
        report[label].add(
            q.r[shared] - trace,
            trace,
            area,
            shared,
            index,
            other if label == "first" else own if label == "second" else None,
        )


def test(a, data):
    o, s, v, valid = build(data.mesh, data.fine)
    t = topology(data.fine)
    support, c, z = convention(a, t)
    op = integrator(s, t, o)
    proj = basis(data)
    cases = frames(a, data)
    storage = np.stack([v.matrix @ (y.z - x.z) / 3600 for x, y in itertools.pairwise(cases)])
    dual = {k: {j: Local() for j in ["first", "second", "mean"]} for k in ["linear", "element"]}
    full = (o.degree == 2) & s.covered
    masks = {
        "full": full,
        "gate": o.gate,
        "interior": full & (abs(o.B).T @ data.mesh.inside.astype(float) == 2),
        "exterior": full & (abs(o.B).T @ data.mesh.inside.astype(float) == 0),
    }
    coarse = {k: {j: Local() for j in masks} for k in ["fine_nodes", "linear", "element"]}
    rotated = []
    apertures = []
    for index, r in enumerate(quadrature(cases)):
        area = aperture(data, s, o, r)
        apertures.append(area)
        height = data.fine.bed + r.z
        u, w = r.velocity.T
        g = SimpleNamespace(
            **{**vars(r), "velocity": np.column_stack((c * u - z * w, z * u + c * w))}
        )
        pair = faces(data, o, s, proj, g, g, 0.0)
        east = {k: pair[k] for k in ["direct", "fine_nodes"]}
        for mode, record in dual.items():
            east[mode] = flux(op, recover(t, height, g.velocity, mode))
        rotated.append(east)
        if index % 2:
            continue
        rows = faces(data, o, s, proj, r, r, 0.0)
        for mode, record in dual.items():
            q = recover(t, height, r.velocity, mode)
            compare_traces(record, t, q, r, height, index // 2)
            rows[mode] = flux(op, q)
        for mode in coarse:
            for key, mask in masks.items():
                ref = rows["direct"][mask]
                coarse[mode][key].add(
                    rows[mode][mask] - ref, ref, area[mask], np.flatnonzero(mask), index // 2
                )

    def report(d):
        return {k: {j: x.result() for j, x in row.items()} for k, row in d.items()}

    return {
        "orientation": support,
        "compass": diagnostics(stack(rotated), np.stack(apertures), o, valid, data, storage),
        "half_edge": report(dual),
        "coarse": report(coarse),
    }


if __name__ == "__main__":
    args = parser().parse_args()
    data = origin(args)
    verify(args, data)
    save(args.out, test(args, data))
