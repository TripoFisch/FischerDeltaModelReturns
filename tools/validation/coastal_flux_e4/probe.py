"""Declared sixteen-point P2 development probe; no observations or tuning."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_flux_e3.probe import Inputs as P1Inputs, sha, summary
from .extrema import triangle_extrema
from .method import Correction, product_moments

HERE = Path(__file__).resolve().parent


class Inputs(P1Inputs):
    def __init__(self, root):
        super().__init__(root)
        original = self.model
        self.plan = json.loads((HERE / "plan.json").read_text())
        self.model = Correction(original.xy, original.tri, self.bed, original.edges[original.join], original.edges[original.open])
        m = self.model
        a, b = m.edges.T
        self.normals = np.c_[m.xy[b, 1] - m.xy[a, 1], m.xy[a, 0] - m.xy[b, 0]]
        self.edge_owner = np.array([owner[0] for owner in m.owners])
        self.edge_sign = np.array([sign[0] for sign in m.signs])
        self.edge_local = np.array([[int(np.flatnonzero(m.tri[owner[0]] == v)[0]) for v in edge]
                                    for owner, edge in zip(m.owners, m.edges)])
        self.other_owner = np.array([m.owners[k][1] for k in m.interior])
        self.other_local = np.array([[int(np.flatnonzero(m.tri[m.owners[k][1]] == v)[0]) for v in m.edges[k]] for k in m.interior])

    def forcing_moments(self, fields):
        h, u, bh, bu = fields
        m = self.model
        normal = self.normals[m.join] * self.coast_sign[:, None]
        coast = product_moments(m.xy, m.edges[m.join], normal, h, u)
        # Both first moments use the SAME spatial direction, not Bay node IDs.
        bay = product_moments(self.bay_xy, self.bay_trace_edges, -normal, bh, bu)
        return tuple(-a-b for a, b in zip(bay, coast))


def diagnostics(inputs, fields, psi):
    m = inputs.model
    h, u, bh, bu = fields
    qv = m.transport_vertices(psi)
    qe = qv[inputs.edge_owner[:, None], inputs.edge_local]
    trace = np.einsum("eiv,ev->ei", qe, inputs.normals)
    flux = trace.mean(axis=1) * inputs.edge_sign
    first = (trace[:, 1]-trace[:, 0])/6 * inputs.edge_sign
    cell = np.zeros(len(m.tri))
    np.add.at(cell, inputs.edge_owner, flux)
    other_q = qv[inputs.other_owner[:, None], inputs.other_local]
    other_trace = np.einsum("eiv,ev->ei", other_q, inputs.normals[m.interior])
    # The other triangle's outward sign is the opposite of the first owner's.
    np.add.at(cell, inputs.other_owner, -other_trace.mean(axis=1)*inputs.edge_sign[m.interior])
    normal_jump = trace[m.interior]-other_trace
    tangent = (m.xy[m.edges[m.interior, 1]]-m.xy[m.edges[m.interior, 0]]) / np.linalg.norm(inputs.normals[m.interior], axis=1)[:, None]
    jump = np.abs(np.einsum("eiv,ev->ei", qe[m.interior]-other_q, tangent)) / h[m.edges[m.interior]]
    gq = np.einsum("tiv,tij->tvj", qv, m.gradient)
    div = np.trace(gq, axis1=1, axis2=2)
    target0, target1 = inputs.forcing_moments(fields)
    analytic_speed, analytic_gradient = triangle_extrema(h[m.tri], u[m.tri], qv, m.gradient)
    control_speed = float(np.linalg.norm(u, axis=1).max())
    control_gradient = float(np.linalg.norm(np.einsum("tiv,tij->tvj", u[m.tri], m.gradient), axis=(1, 2)).max())
    bary = np.array([[1., 0., 0.], [0., 1., 0.], [0., 0., 1.], [.5, .5, 0.], [.5, 0., .5], [0., .5, .5], [1/3, 1/3, 1/3]])
    sample_velocity = m.point_velocity(psi, h, u, np.repeat(np.arange(len(m.tri)), len(bary)), np.tile(bary, (len(m.tri), 1)))
    s = np.array([0., .25, .5, .75, 1.])
    ce, be = m.edges[m.join], inputs.bay_trace_edges
    ch = h[ce[:, :1]]*(1-s)+h[ce[:, 1:]]*s
    bdepth = bh[be[:, :1]]*(1-s)+bh[be[:, 1:]]*s
    cu = u[ce[:, 0], None]*(1-s[:, None])+u[ce[:, 1], None]*s[:, None]
    bvel = bu[be[:, 0], None]*(1-s[:, None])+bu[be[:, 1], None]*s[:, None]
    cn = inputs.normals[m.join]*inputs.coast_sign[:, None]/np.linalg.norm(inputs.normals[m.join], axis=1)[:, None]
    bay_trace = -bdepth*np.einsum("epv,ev->ep", bvel, cn)
    before_trace = -ch*np.einsum("epv,ev->ep", cu, cn)
    qq = qe[m.join, :1]*(1-s[:, None])+qe[m.join, 1:] * s[:, None]
    after_trace = before_trace-np.einsum("epv,ev->ep", qq, cn)
    threshold = .1*float(np.max(np.abs(bay_trace)))
    strong = np.abs(bay_trace) > threshold
    spatial = {}
    for name, values in (("control", before_trace), ("E4", after_trace)):
        branch_strong = np.abs(values)>threshold
        spatial[name] = {"difference_m2_s": summary(values-bay_trace),
                         "counterflow_points_on_bay_strong_mask": int(np.sum(strong & (values*bay_trace<0))),
                         "strong_counterflow_points": int(np.sum(strong & branch_strong & (values*bay_trace<0))),
                         "branch_weak_points_on_bay_strong_mask": int(np.sum(strong & ~branch_strong)),
                         "strong_points": int(strong.sum()), "threshold_m2_s": threshold,
                         "points": int(values.size), "mask": "same fixed Bay-strong mask for both branches"}
    speed_ratio = float(analytic_speed.max()/control_speed) if control_speed else None
    gradient_ratio = float(analytic_gradient.max()/control_gradient) if control_gradient else None
    result = {"cell_added_flux_m3_s": summary(cell), "join_flux_residual_m3_s": summary(flux[m.join]-target0),
              "join_first_moment_residual_m3_s": summary(first[m.join]-target1),
              "shore_added_flux_m3_s": summary(flux[m.land]), "shore_added_normal_trace_m3_s": summary(trace[m.land]),
              "interior_normal_jump_m3_s": summary(normal_jump), "cell_added_divergence_volume_m3_s": summary(div*m.area),
              "boundary_added_net_m3_s": float(flux[m.boundary].sum()), "open_added_m3_s": float(flux[m.open].sum()),
              "join_added_m3_s": float(flux[m.join].sum()), "minimum_H_m": float(min(h.min(), bh[inputs.bay_edges].min())),
              "control_max_speed_m_s": control_speed, "sampled_max_speed_m_s": float(np.linalg.norm(sample_velocity, axis=1).max()),
              "analytic_max_speed_m_s": float(analytic_speed.max()), "max_speed_ratio": speed_ratio,
              "control_max_gradient_s_inv": control_gradient, "analytic_max_interior_gradient_s_inv": float(analytic_gradient.max()),
              "max_gradient_ratio": gradient_ratio, "max_tangent_jump_m_s": float(jump.max(initial=0.)),
              "max_tangent_jump_over_control_max_speed": float(jump.max(initial=0.)/control_speed) if control_speed else None,
              "worst_speed_triangle": int(np.argmax(analytic_speed)), "worst_gradient_triangle": int(np.argmax(analytic_gradient)),
              "spatial_trace": spatial}
    gate = inputs.plan["gates"]
    errors = [result[k]["max_abs"] for k in ("cell_added_flux_m3_s", "join_flux_residual_m3_s", "shore_added_flux_m3_s",
              "shore_added_normal_trace_m3_s", "interior_normal_jump_m3_s", "cell_added_divergence_volume_m3_s")]
    result["gates"] = {"flux": max(abs(result["boundary_added_net_m3_s"]), *errors) <= gate["absolute_flux_residual_m3_s"],
                       "first_moment": result["join_first_moment_residual_m3_s"]["max_abs"] <= gate["absolute_first_moment_residual_m3_s"],
                       "speed": speed_ratio is not None and speed_ratio <= gate["maximum_speed_over_control"],
                       "gradient": gradient_ratio is not None and gradient_ratio <= gate["maximum_within_cell_gradient_over_control"],
                       "tangent_jump": result["max_tangent_jump_over_control_max_speed"] is not None and
                       result["max_tangent_jump_over_control_max_speed"] <= gate["maximum_interior_tangential_jump_over_control_max_speed"]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    declaration = {"plan": json.loads((HERE/"plan.json").read_text()),
                   "source_sha256": {str(p.relative_to(HERE)): sha(p) for p in sorted(HERE.glob("*")) if p.is_file()},
                   "inherited_E3_source_sha256": {name: sha(HERE.parent/"coastal_flux_e3"/name) for name in ("method.py", "probe.py", "plan.json")}}
    (args.output/"declaration.json").write_text(json.dumps(declaration, indent=2)+"\n")
    start = time.monotonic()
    try:
        inputs = Inputs(args.root)
        m = inputs.model
        difference = m.assemble(8)-m.stiffness
        quadrature_difference = float(np.linalg.norm(difference.data)/np.linalg.norm(m.stiffness.data))
        rows, arrays = [], {"edges": m.edges}
        def record(index, fraction, psi, label, decoded=None):
            fields = inputs.fields(index, fraction)
            decoded = sum(x.astype(float) for x in split_float32(psi)) if decoded is None else decoded
            rows.append({"label": label, "hour_index": index, "fraction": fraction,
                         "time": float(inputs.times[index]+fraction*3600),
                         "float64": diagnostics(inputs, fields, psi), "serialized_hi_lo": diagnostics(inputs, fields, decoded)})
            arrays[label] = psi
        for index in inputs.plan["development"]["hour_indices"]:
            record(index, 0., m.solve(*inputs.forcing_moments(inputs.fields(index))), f"hour_{index}")
        for index in inputs.plan["development"]["interval_indices"]:
            left, mid, right = [m.solve(*inputs.forcing_moments(inputs.fields(index, a))) for a in (0., .5, 1.)]
            bubble = mid-(left+right)/2
            arrays[f"bubble_{index}"] = bubble
            packed = [sum(x.astype(float) for x in split_float32(p)) for p in (left, right, bubble)]
            for a in inputs.plan["development"]["interval_fractions"]:
                record(index, a, interpolate_psi(left, right, bubble, a), f"interval_{index}_{a}", interpolate_psi(*packed, a))
        result = {"completed": True, "all_development_gates_pass": all(all(r[mode]["gates"].values()) for r in rows for mode in ("float64", "serialized_hi_lo")),
                  "native_candidate_eligible": False, "eligibility_reason": "Development only; full cohort and actual native/current/dye tests remain required.",
                  "rows": rows, "geometry": {"vertices": m.n, "edges": len(m.edges), "total_P2_DOFs": m.dof_n, "triangles": len(m.tri),
                    "join_edges": len(m.join), "land_edges": len(m.land), "open_edges": len(m.open), "components": m.components},
                  "input_sha256": sha(inputs.path), "geometry_sha256": {"bay": sha(inputs.geo_path), "coast": sha(inputs.coast_geo_path)},
                  "geometry_rounding": inputs.geometry_rounding, "energy_assembly_relative_norm_change_8_to16": quadrature_difference,
                  "elapsed_s": time.monotonic()-start}
        np.savez_compressed(args.output/"solutions.npz", **arrays)
        (args.output/"results.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
        print(json.dumps({k: v for k, v in result.items() if k != "rows"}), flush=True)
    except Exception as error:
        (args.output/"failed.json").write_text(json.dumps({"error": str(error), "type": type(error).__name__, "elapsed_s": time.monotonic()-start}, indent=2)+"\n")
        raise


if __name__ == "__main__":
    main()
