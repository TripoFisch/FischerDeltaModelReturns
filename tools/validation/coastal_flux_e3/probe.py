"""Fixed four-hour development probe; no observations, fitting or publication.

python -m tools.validation.coastal_flux_e3.probe HROOT NEW_OUTPUT
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from .method import Correction, exact_product_flux, interpolate_field, interpolate_psi, split_float32, topology

HERE = Path(__file__).resolve().parent
OPERATOR_CORRECTION = ("Before any E3 field outcomes, use the serialized control coast.json geometry/depth consumed by native, "
                       "rather than the unrounded source-series geometry. Connectivity/node order and existing publication "
                       "rounding bounds are verified. Physics, fixed cases and numerical thresholds are unchanged.")
ARITHMETIC_CORRECTION = ("After the first i3 probe passed its16 declared points, review found NumPy2 could multiply the "
                         "right F32 endpoint before widening it. Both endpoint arrays now widen to f64 before interpolation, "
                         "matching native. The i3 attempt is retained; physics, cases and thresholds are unchanged.")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Inputs:
    def __init__(self, root):
        self.plan = json.loads((HERE / "plan.json").read_text())
        self.path = Path(root) / self.plan["input"]["relative_path"]
        if sha(self.path) != self.plan["input"]["sha256"]:
            raise ValueError("Frozen series identity failed")
        with np.load(self.path) as data:
            self.values = {key: data[key] for key in data.files}
        d = self.values
        self.times = d["t"]
        if len(self.times) != 337 or not np.all(np.diff(self.times) == 3600):
            raise ValueError("Complete frozen hourly support is required")
        self.geo_path = self.path.parent / "branches/control/geometry/bay.json"
        bay = json.loads(self.geo_path.read_text())
        self.bay_xy = np.c_[bay["x"], bay["y"]]
        self.bay_bed = np.asarray(bay["depth_m"])
        self.bay_used = d["bay_used"]
        self.coast_geo_path = self.path.parent / "branches/control/geometry/coast.json"
        coast = json.loads(self.coast_geo_path.read_text())
        xy, tri = np.c_[coast["x"], coast["y"]], np.asarray(coast["triangles"])
        self.bed = np.asarray(coast["depth_m"])
        join, opened = np.asarray(coast["edges"]["bay"]), np.asarray(coast["edges"]["open"])
        original_xy = np.c_[d["coast_x"], d["coast_y"]]
        if (xy.shape != original_xy.shape or self.bed.shape != d["coast_depth"].shape
                or not np.array_equal(tri, d["coast_tri"])
                or not np.array_equal(np.sort(join, axis=1), np.sort(d["coast_join"], axis=1))
                or not np.array_equal(np.sort(opened, axis=1), np.sort(d["coast_open"], axis=1))
                or np.max(np.abs(xy - original_xy)) > .05000001
                or np.max(np.abs(self.bed - d["coast_depth"])) > .005000001):
            raise ValueError("Serialized geometry differs beyond its declared rounding or node/connectivity order")
        self.geometry_rounding = {"maximum_coordinate_change_m": float(np.max(np.abs(xy - original_xy))),
                                  "maximum_depth_change_m": float(np.max(np.abs(self.bed - d["coast_depth"])))}
        self.model = Correction(xy, tri, self.bed, join, opened)
        if len(self.model.join) != 66:
            raise ValueError("Expected exactly66 shared edges")
        edges, owners, signs = topology(self.bay_xy, np.asarray(bay["triangles"]))
        bykey = {tuple(edge): i for i, edge in enumerate(edges)}
        def places(xy, edge):
            return tuple(sorted(tuple(xy[node]) for node in edge))
        donor = {}
        for edge in bay["edges"]["coast"]:
            k = bykey[tuple(sorted(edge))]
            if len(owners[k]) != 1:
                raise ValueError("Bay join edge is not a boundary")
            key = places(self.bay_xy, edge)
            if key in donor:
                raise ValueError("Duplicate Bay boundary edge")
            donor[key] = (edges[k], signs[k][0])
        target = [places(self.model.xy, edge) for edge in self.model.edges[self.model.join]]
        if set(target) != set(donor) or len(target) != len(donor):
            raise ValueError("Exact donor/receiver edge bijection is required")
        self.bay_edges = np.array([donor[key][0] for key in target])
        self.bay_sign = np.array([donor[key][1] for key in target])
        self.coast_sign = np.array([self.model.signs[k][0] for k in self.model.join])
        # Trace samples must refer to the same spatial direction, independent
        # of the two meshes' node numbering.
        self.bay_trace_edges = self.bay_edges.copy()
        for k, coast_edge in enumerate(self.model.edges[self.model.join]):
            if not np.array_equal(self.bay_xy[self.bay_trace_edges[k, 0]], self.model.xy[coast_edge[0]]):
                self.bay_trace_edges[k] = self.bay_trace_edges[k, ::-1]

    def fields(self, index, fraction=0.):
        d = self.values
        if not 0 <= index < len(self.times) or not 0 <= fraction <= 1 or (fraction and index == len(self.times) - 1):
            raise ValueError("No extrapolation beyond actual hourly support")
        def value(name):
            left = np.asarray(d[name][index], dtype=float)
            return left if fraction == 0 else interpolate_field(left, d[name][index + 1], fraction)
        u = np.c_[value("coast_control_u"), value("coast_control_v")]
        h = self.bed + value("coast_control_level")
        bu = np.c_[value("bay_control_u")[self.bay_used], value("bay_control_v")[self.bay_used]]
        bh = self.bay_bed + value("bay_control_level")[self.bay_used]
        if min(np.min(h), np.min(bh[self.bay_edges])) < .1 or not all(np.isfinite(x).all() for x in (u, h, bu, bh)):
            raise ValueError("The fixed fully wet finite-field gate failed")
        return h, u, bh, bu

    def forcing(self, fields):
        h, u, bh, bu = fields
        model = self.model
        bay = exact_product_flux(self.bay_xy, self.bay_edges, self.bay_sign, bh, bu)
        coast = exact_product_flux(model.xy, model.edges[model.join], self.coast_sign, h, u)
        return -bay - coast


def summary(values):
    x = np.asarray(values)
    return {"max_abs": float(np.max(np.abs(x), initial=0.)), "rms": float(np.sqrt(np.mean(x * x))) if x.size else 0.}


def diagnostics(inputs, fields, psi):
    m = inputs.model
    h, u, bh, bu = fields
    q = m.transport(psi)
    a, b = m.edges.T
    normals = np.c_[m.xy[b, 1] - m.xy[a, 1], m.xy[a, 0] - m.xy[b, 0]]
    outward = np.zeros(len(m.edges))
    cell = np.zeros(len(m.tri))
    normal_jump = []
    tangent_jump = []
    for k, owners in enumerate(m.owners):
        for owner, sign in zip(owners, m.signs[k]):
            flux = np.dot(q[owner], normals[k]) * sign
            cell[owner] += flux
            if len(owners) == 1:
                outward[k] = flux
        if len(owners) == 2:
            diff = q[owners[0]] - q[owners[1]]
            normal_jump.append(np.dot(diff, normals[k]))
            tangent = (m.xy[b[k]] - m.xy[a[k]]) / np.linalg.norm(normals[k])
            tangent_jump.append(abs(np.dot(diff, tangent)) / min(h[a[k]], h[b[k]]))
    target = inputs.forcing(fields)
    grad_u = np.einsum("tiv,tij->tvj", u[m.tri], m.gradient)
    grad_h = np.einsum("ti,tij->tj", h[m.tri], m.gradient)
    extremes = np.c_[h[m.tri].min(axis=1), h[m.tri].max(axis=1)]
    grad_new = grad_u[:, None] - q[:, None, :, None] * grad_h[:, None, None, :] / extremes[:, :, None, None]**2
    old_gradient_max = np.linalg.norm(grad_u, axis=(1, 2)).max()
    new_gradient_max = np.linalg.norm(grad_new, axis=(2, 3)).max()
    bary = np.array([[1., 0., 0.], [0., 1., 0.], [0., 0., 1.], [.5, .5, 0.], [.5, 0., .5], [0., .5, .5], [1/3, 1/3, 1/3]])
    cells = np.repeat(np.arange(len(m.tri)), len(bary))
    new_velocity = m.point_velocity(psi, h, u, cells, np.tile(bary, (len(m.tri), 1)))
    old_speed_max = float(np.linalg.norm(u, axis=1).max())
    new_speed_max = float(np.linalg.norm(new_velocity, axis=1).max())
    # Exact spatial traces at the five fixed edge fractions; these are not
    # inferred from matching the zeroth integral moment.
    t = np.array([0., .25, .5, .75, 1.])
    ce = m.edges[m.join]
    be = inputs.bay_trace_edges
    ch = h[ce[:, :1]] * (1 - t) + h[ce[:, 1:]] * t
    bdepth = bh[be[:, :1]] * (1 - t) + bh[be[:, 1:]] * t
    cu = u[ce[:, 0], None] * (1 - t[:, None]) + u[ce[:, 1], None] * t[:, None]
    bvel = bu[be[:, 0], None] * (1 - t[:, None]) + bu[be[:, 1], None] * t[:, None]
    co = np.array([m.owners[k][0] for k in m.join])
    length = np.linalg.norm(normals[m.join], axis=1)
    cn = normals[m.join] * inputs.coast_sign[:, None] / length[:, None]
    # Bay outward is the opposite direction of the receiving coast outward.
    bay_trace = -bdepth * np.einsum("epv,ev->ep", bvel, cn)
    before_trace = -ch * np.einsum("epv,ev->ep", cu, cn)
    after_trace = before_trace - np.einsum("ev,ev->e", q[co], cn)[:, None]
    threshold = .1 * float(np.max(np.abs(bay_trace)))
    bay_strong = np.abs(bay_trace) > threshold
    traces = {}
    for name, trace in (("control", before_trace), ("E3", after_trace)):
        branch_strong = np.abs(trace) > threshold
        traces[name] = {"difference_m2_s": summary(trace - bay_trace),
                        "counterflow_points_on_bay_strong_mask": int(np.sum(bay_strong & (trace * bay_trace < 0))),
                        "strong_counterflow_points": int(np.sum(bay_strong & branch_strong & (trace * bay_trace < 0))),
                        "branch_weak_points_on_bay_strong_mask": int(np.sum(bay_strong & ~branch_strong)),
                        "strong_points": int(bay_strong.sum()), "mask": "fixed Bay-strong for both branches",
                        "threshold_m2_s": threshold, "points": int(trace.size)}
    gradients_ratio = float(new_gradient_max / old_gradient_max) if old_gradient_max > 0 else (0. if new_gradient_max == 0 else None)
    out = {"cell_added_flux_m3_s": summary(cell), "join_flux_residual_m3_s": summary(outward[m.join] - target),
           "shore_added_flux_m3_s": summary(outward[m.land]), "interior_normal_jump_m3_s": summary(normal_jump),
           "boundary_added_net_m3_s": float(outward[m.boundary].sum()), "open_added_m3_s": float(outward[m.open].sum()),
           "join_added_m3_s": float(outward[m.join].sum()), "minimum_H_m": float(min(h.min(), bh[inputs.bay_edges].min())),
           "control_max_speed_m_s": old_speed_max, "sampled_max_speed_m_s": new_speed_max,
           "sampled_max_speed_ratio": new_speed_max / old_speed_max,
           "control_max_gradient_s_inv": float(old_gradient_max), "analytic_max_interior_gradient_s_inv": float(new_gradient_max),
           "max_gradient_ratio": gradients_ratio, "max_tangent_jump_m_s": float(max(tangent_jump, default=0.)),
           "max_tangent_jump_over_control_max_speed": float(max(tangent_jump, default=0.)) / old_speed_max,
           "spatial_trace": traces}
    gate = inputs.plan["gates"]
    out["gates"] = {"flux": max(abs(out["boundary_added_net_m3_s"]), *[out[k]["max_abs"] for k in
                    ("cell_added_flux_m3_s", "join_flux_residual_m3_s", "shore_added_flux_m3_s", "interior_normal_jump_m3_s")])
                    <= gate["absolute_flux_residual_m3_s"],
                    "speed": out["sampled_max_speed_ratio"] <= gate["maximum_speed_over_control"],
                    "gradient": gradients_ratio is not None and gradients_ratio <= gate["maximum_within_cell_gradient_over_control"],
                    "tangent_jump": out["max_tangent_jump_over_control_max_speed"] <= gate["maximum_interior_tangential_jump_over_control_max_speed"]}
    return out


def main():
    import resource

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    declaration = {"plan": json.loads((HERE / "plan.json").read_text()),
                   "pre_outcome_operator_correction": OPERATOR_CORRECTION,
                   "post_probe_arithmetic_correction": ARITHMETIC_CORRECTION,
                   "source_sha256": {p.name: sha(p) for p in sorted(HERE.glob("*")) if p.is_file()}}
    (args.output / "declaration.json").write_text(json.dumps(declaration, indent=2) + "\n")
    start = time.time()
    try:
        inputs = Inputs(args.root)
        rows, arrays = [], {}
        def record(index, fraction, psi, label, decoded_psi=None):
            fields = inputs.fields(index, fraction)
            hi, lo = split_float32(psi)
            decoded = hi.astype(float) + lo.astype(float) if decoded_psi is None else decoded_psi
            rows.append({"label": label, "hour_index": index, "fraction": fraction,
                         "time": float(inputs.times[index] + fraction * 3600),
                         "float64": diagnostics(inputs, fields, psi), "serialized_hi_lo": diagnostics(inputs, fields, decoded)})
            arrays[label] = psi
        for index in inputs.plan["development"]["hour_indices"]:
            record(index, 0., inputs.model.solve(inputs.forcing(inputs.fields(index))), f"hour_{index}")
        for index in inputs.plan["development"]["interval_indices"]:
            left, mid, right = [inputs.model.solve(inputs.forcing(inputs.fields(index, f))) for f in (0., .5, 1.)]
            bubble = mid - (left + right) / 2
            arrays[f"bubble_{index}"] = bubble
            # Quantize each coefficient once, as native will; evaluating and
            # then packing the pointwise psi would not test the time contract.
            packed = [sum((x.astype(float) for x in split_float32(p))) for p in (left, right, bubble)]
            for fraction in inputs.plan["development"]["interval_fractions"]:
                record(index, fraction, interpolate_psi(left, right, bubble, fraction), f"interval_{index}_{fraction}",
                       interpolate_psi(*packed, fraction))
        result = {"completed": True, "all_development_gates_pass": all(all(row[mode]["gates"].values()) for row in rows
                    for mode in ("float64", "serialized_hi_lo")), "rows": rows,
                  "geometry": {"nodes": inputs.model.n, "triangles": len(inputs.model.tri), "join_edges": len(inputs.model.join),
                               "land_edges": len(inputs.model.land), "open_edges": len(inputs.model.open),
                               "components": inputs.model.components},
                  "input_sha256": sha(inputs.path), "geometry_sha256": {"bay": sha(inputs.geo_path), "coast": sha(inputs.coast_geo_path)},
                  "geometry_rounding": inputs.geometry_rounding,
                  "elapsed_s": time.time() - start, "peak_rss_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        np.savez_compressed(args.output / "solutions.npz", **arrays)
        (args.output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
        print(json.dumps({k: v for k, v in result.items() if k != "rows"}), flush=True)
    except Exception as error:
        (args.output / "failed.json").write_text(json.dumps({"error": str(error), "type": type(error).__name__,
                                                            "elapsed_s": time.time() - start}, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
