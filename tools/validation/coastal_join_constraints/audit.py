"""Independent Cartesian polynomial reconstruction and continuous field audit.

No candidate basis-gradient or extremum routine is used. P2 coefficients are
recovered by six-point interpolation in translated/scaled Cartesian coordinates.
Edge rational numerators are reconstructed from three evaluations before an
independent polynomial companion-root search.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from tools.validation.coastal_flux_e4.probe import Inputs


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def roots_on_edge(coeff):
    c = np.asarray(coeff)
    n = len(c)
    points = np.zeros((n, c.shape[1]+1))
    points[:, 1] = 1.
    degree = np.max(np.where(c != 0, np.arange(c.shape[1]), 0), axis=1)
    for d in range(1, c.shape[1]):
        ids = np.flatnonzero(degree == d)
        if not len(ids):
            continue
        companion = np.zeros((len(ids), d, d))
        companion[:, :, -1] = -c[ids, :d]/c[ids, d, None]
        if d > 1:
            companion[:, np.arange(1, d), np.arange(d-1)] = 1.
        r = np.linalg.eigvals(companion)
        valid = (np.abs(r.imag) < 1e-7) & (r.real >= -1e-10) & (r.real <= 1+1e-10)
        points[ids, 2:2+d] = np.where(valid, np.clip(r.real, 0, 1), 0.)
    return points


def edge_maximum(samples, h0, dh, power):
    """Numerator vector values at s=0,.5,1 -> exact squared rational maximum."""
    p0, pm, p1 = samples[:, 0], samples[:, 1], samples[:, 2]
    p2 = 2*(p1+p0-2*pm)
    p1 = p1-p0-p2
    polynomial = np.stack([p0, p1, p2], axis=1)
    squared = np.zeros((len(samples), 5))
    for a in range(3):
        for b in range(3):
            squared[:, a+b] += np.sum(polynomial[:, a]*polynomial[:, b], axis=1)
    # Derivative: H * d|N|²/ds - power * H' * |N|².
    derivative = np.zeros_like(squared)
    derivative[:, :4] = squared[:, 1:]*np.arange(1, 5)[None, :]*h0[:, None]
    derivative += squared*(np.arange(5)-power)[None, :]*dh[:, None]
    if power == 4:
        derivative = derivative[:, :4]  # Leading term is identically zero.
    s = roots_on_edge(derivative)
    vector = polynomial[:, 0, None]+polynomial[:, 1, None]*s[..., None]+polynomial[:, 2, None]*s[..., None]**2
    return np.sqrt(np.max(np.sum(vector*vector, axis=-1)/(h0[:, None]+dh[:, None]*s)**power, axis=1))


class CartesianAudit:
    def __init__(self, inputs):
        self.i, self.m = inputs, inputs.model
        m = self.m
        vertices = m.xy[m.tri]
        self.scale = np.linalg.norm(vertices[:, 1]-vertices[:, 0], axis=1)
        points = np.concatenate([vertices, (vertices[:, [0, 1, 2]]+vertices[:, [1, 2, 0]])/2], axis=1)
        local = (points-vertices[:, :1])/self.scale[:, None, None]
        x, y = local.transpose(2, 0, 1)
        vandermonde = np.stack([np.ones_like(x), x, y, x*x, x*y, y*y], axis=-1)
        self.inverse = np.linalg.inv(vandermonde)
        self.local = local[:, :3]
        affine = np.concatenate([np.ones((*self.local.shape[:2], 1)), self.local], axis=2)
        self.affine_inverse = np.linalg.inv(affine)

    def evaluate(self, psi, fields):
        m, i = self.m, self.i
        nodal = psi[m.dofs]
        coefficient = np.einsum("tij,tj->ti", self.inverse, nodal-nodal[:, :1])
        x, y = self.local.transpose(2, 0, 1)
        q = np.stack([coefficient[:, 2, None]+coefficient[:, 4, None]*x+2*coefficient[:, 5, None]*y,
                      -coefficient[:, 1, None]-2*coefficient[:, 3, None]*x-coefficient[:, 4, None]*y], axis=-1)/self.scale[:, None, None]
        h, u = fields[0][m.tri], fields[1][m.tri]
        gh = np.einsum("tij,tj->ti", self.affine_inverse, h)[:, 1:]/self.scale[:, None]
        gu = np.einsum("tij,tjv->tiv", self.affine_inverse, u)[:, 1:].transpose(0, 2, 1)/self.scale[:, None, None]
        gq = np.einsum("tij,tjv->tiv", self.affine_inverse, q)[:, 1:].transpose(0, 2, 1)/self.scale[:, None, None]
        maximum_speed, maximum_gradient = np.zeros(len(h)), np.zeros(len(h))
        s = np.array([0., .5, 1.])
        for a, b in ((0, 1), (1, 2), (2, 0)):
            hh = h[:, a, None]*(1-s)+h[:, b, None]*s
            uu = u[:, a, None]*(1-s[:, None])+u[:, b, None]*s[:, None]
            qq = q[:, a, None]*(1-s[:, None])+q[:, b, None]*s[:, None]
            speed = edge_maximum(uu*hh[..., None]+qq, h[:, a], h[:, b]-h[:, a], 2)
            numerator = gu[:, None]*hh[:, :, None, None]**2+gq[:, None]*hh[:, :, None, None]-qq[..., None]*gh[:, None, None, :]
            gradient = edge_maximum(numerator.reshape(len(h), 3, 4), h[:, a], h[:, b]-h[:, a], 4)
            maximum_speed = np.maximum(maximum_speed, speed)
            maximum_gradient = np.maximum(maximum_gradient, gradient)
        control_speed = float(np.linalg.norm(fields[1], axis=1).max())
        control_gradient = float(np.linalg.norm(gu, axis=(1, 2)).max())
        qe = q[i.edge_owner[:, None], i.edge_local]
        a, b = m.edges.T
        normal = np.c_[m.xy[b, 1]-m.xy[a, 1], m.xy[a, 0]-m.xy[b, 0]]
        trace = np.einsum("eiv,ev->ei", qe, normal)
        signs = np.array([s[0] for s in m.signs])
        flux = trace.mean(axis=1)*signs
        first = (trace[:, 1]-trace[:, 0])*signs/6
        qo = q[i.other_owner[:, None], i.other_local]
        normal_jump = trace[m.interior]-np.einsum("eiv,ev->ei", qo, normal[m.interior])
        tangent = (m.xy[b[m.interior]]-m.xy[a[m.interior]])/np.linalg.norm(normal[m.interior], axis=1)[:, None]
        jump = np.abs(np.einsum("eiv,ev->ei", qe[m.interior]-qo, tangent))/fields[0][m.edges[m.interior]]
        target0, target1 = i.forcing_moments(fields)
        cell_divergence_volume = np.trace(gq, axis1=1, axis2=2)*m.area
        flux_error = max(float(np.max(np.abs(normal_jump))), float(np.max(np.abs(cell_divergence_volume))),
            float(np.max(np.abs(flux[m.join]-target0))), float(np.max(np.abs(trace[m.land]))), abs(float(flux[m.boundary].sum())))
        first_error = float(np.max(np.abs(first[m.join]-target1)))
        ratios = [float(maximum_speed.max()/control_speed), float(maximum_gradient.max()/control_gradient), float(jump.max()/control_speed)]
        return {"max_speed_m_s": float(maximum_speed.max()), "max_gradient_s_inv": float(maximum_gradient.max()),
            "speed_ratio": ratios[0], "gradient_ratio": ratios[1], "tangent_ratio": ratios[2],
            "max_flux_error_m3_s": flux_error, "max_first_moment_error_m3_s": first_error,
            "all_original_gates_pass": flux_error <= .01 and first_error <= .01 and ratios[0] <= 2 and ratios[1] <= 2 and ratios[2] <= 1}


def main(inputs_factory=Inputs, audit_factory=CartesianAudit):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("results", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    result = json.loads((a.results/"results.json").read_text())
    i = inputs_factory(a.input)
    audit = audit_factory(i)
    rows = []
    cache = {}

    def decode(v):
        hi = v.astype(np.float32)
        low = (v-hi.astype(float)).astype(np.float32)
        return hi.astype(float)+low.astype(float)

    def endpoint(k):
        if k not in cache:
            cache[k] = decode(np.load(a.results/"tasks"/f"hour-{k:03d}"/"solution.npz")["psi"])
        return cache[k]

    for row in result["rows"]:
        k, f = row["hour_index"], row["fraction"]
        if f:
            bubble = decode(np.load(a.results/"tasks"/f"interval-{k:03d}"/"solution.npz")["bubble"])
            psi = (1-f)*endpoint(k)+f*endpoint(k+1)+4*f*(1-f)*bubble
        else:
            psi = endpoint(k)
        check = audit.evaluate(psi, i.fields(k, f))
        original = row["serialized_hi_lo"]
        check["label"] = row["label"]
        check["speed_difference_m_s"] = check["max_speed_m_s"]-original["analytic_max_speed_m_s"]
        check["gradient_difference_s_inv"] = check["max_gradient_s_inv"]-original["analytic_max_interior_gradient_s_inv"]
        check["gate_agreement"] = check["all_original_gates_pass"] == all(original["gates"].values())
        rows.append(check)
    receipt = {"success": bool(rows) and all(row["all_original_gates_pass"] and row["gate_agreement"] for row in rows),
        "points": len(rows), "source_sha256": sha(__file__), "results_sha256": sha(a.results/"results.json"),
        "independent_P2_cartesian_reconstruction": True, "continuous_stationary_points": True,
        "max_speed_disagreement_m_s": max(abs(row["speed_difference_m_s"]) for row in rows),
        "max_gradient_disagreement_s_inv": max(abs(row["gradient_difference_s_inv"]) for row in rows), "rows": rows}
    (a.output/"audit.json").write_text(json.dumps(receipt, indent=2, allow_nan=False)+"\n")
    admission = {"all_gates_pass": result["all_gates_pass"], "independent_continuous_pass": receipt["success"],
        "support": result["support"], "plan_sha256": result["plan_sha256"], "results_sha256": receipt["results_sha256"],
        "audit_sha256": sha(a.output/"audit.json"), "points": len(rows)}
    (a.output/"admission.json").write_text(json.dumps(admission, indent=2)+"\n")
    print(json.dumps({k: v for k, v in receipt.items() if k != "rows"}))
    assert receipt["success"]


if __name__ == "__main__":
    main()
