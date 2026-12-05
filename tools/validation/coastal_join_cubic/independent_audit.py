"""Independent cubic-polynomial spatial bounds and flux review at frozen times.

No producer model, derivatives, optimization operators or solver imports.
Reads exact frozen arrays directly, reconstructs canonical topology, and uses
the separate Cartesian cubic value-interpolation oracle for q and dq.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"coastal_current_contest"))
from cubic_sampler import CubicPolynomial

P2_POINTS = np.array([[1., 0., 0.], [0., 1., 0.], [0., 0., 1.], [.5, .5, 0.], [0., .5, .5], [.5, 0., .5]])


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def coefficients(value):
    return np.concatenate([value[:, :3], np.stack([2*value[:, 3]-(value[:, 0]+value[:, 1])/2,
                                                  2*value[:, 4]-(value[:, 1]+value[:, 2])/2,
                                                  2*value[:, 5]-(value[:, 2]+value[:, 0])/2], axis=1)], axis=1)


def decode(value):
    high = value.astype(np.float32)
    low = (value-high.astype(float)).astype(np.float32)
    return high.astype(float)+low.astype(float)


class Audit:
    def __init__(self, source):
        self.source = Path(source)/"results/fields-h2/series.npz"
        geometry = self.source.parent/"branches/control/geometry"
        self.paths = {"series": self.source, "coast": geometry/"coast.json", "bay": geometry/"bay.json"}
        geo, bay = (json.loads(self.paths[k].read_text()) for k in ["coast", "bay"])
        self.initialize_geometry(geo, bay)
        with np.load(self.source) as z:
            self.values = {k: z[k] for k in z.files if k in ["t", "bay_used"] or k.startswith(("coast_raw_", "coast_control_", "bay_control_"))}
        if len(self.values["t"]) != 337 or not np.all(np.diff(self.values["t"]) == 3600):
            raise ValueError("Full frozen support required")

    def initialize_geometry(self, geo, bay):
        """Shared exact geometry; compact inputs supply an explicit field subset."""
        self.xy, self.tri = np.column_stack([geo["x"], geo["y"]]), np.asarray(geo["triangles"], int)
        self.bed, self.bay_bed = np.asarray(geo["depth_m"], float), np.asarray(bay["depth_m"], float)
        owners = {}
        for cell, nodes in enumerate(self.tri):
            for a, b, opposite in [(nodes[0], nodes[1], nodes[2]), (nodes[1], nodes[2], nodes[0]), (nodes[2], nodes[0], nodes[1])]:
                owners.setdefault(tuple(sorted((int(a), int(b)))), []).append((cell, int(opposite)))
        self.edges = np.array(sorted(owners), int)
        self.owners = [owners[tuple(edge)] for edge in self.edges]
        self.left = np.array([item[0][0] for item in self.owners])
        self.interior = np.array([k for k, item in enumerate(self.owners) if len(item) == 2])
        self.boundary = np.array([k for k, item in enumerate(self.owners) if len(item) == 1])
        self.right = np.array([self.owners[k][1][0] for k in self.interior])
        delta = self.xy[self.edges[:, 1]]-self.xy[self.edges[:, 0]]
        self.normal = np.column_stack([delta[:, 1], -delta[:, 0]])
        self.sign = np.array([1 if self.normal[k] @ (self.xy[item[0][1]]-self.xy[self.edges[k, 0]]) < 0 else -1 for k, item in enumerate(self.owners)])
        self.tangent = delta/np.linalg.norm(delta, axis=1)[:, None]
        lookup = {tuple(edge): k for k, edge in enumerate(self.edges)}
        self.join = np.array([lookup[tuple(sorted(edge))] for edge in geo["edges"]["bay"]])
        self.opened = np.array([lookup[tuple(sorted(edge))] for edge in geo["edges"]["open"]])
        self.land = np.setdiff1d(self.boundary, np.r_[self.join, self.opened])
        bay_xy = np.column_stack([bay["x"], bay["y"]])
        bay_lookup = {tuple(point): k for k, point in enumerate(bay_xy)}
        self.bay_edges = np.array([[bay_lookup[tuple(self.xy[node])] for node in edge] for edge in self.edges[self.join]])
        self.oracle = CubicPolynomial(self.xy, self.tri, self.edges)
        local = self.xy[self.tri[:, 1:]]-self.xy[self.tri[:, :1]]
        self.inverse, self.area = np.linalg.inv(local), abs(np.linalg.det(local))/2
    def gradient(self, value):
        local = value[self.tri]
        if value.ndim == 1:
            return np.einsum("cij,cj->ci", self.inverse, local[:, 1:]-local[:, :1])
        return np.einsum("cij,cjv->cvi", self.inverse, local[:, 1:]-local[:, :1])

    def fields(self, index, fraction):
        def value(name):
            left = np.asarray(self.values[name][index], float)
            return left if fraction == 0 else (1-fraction)*left+fraction*np.asarray(self.values[name][index+1], float)
        h = self.bed+value("coast_raw_level")
        u = np.column_stack([value("coast_raw_u"), value("coast_raw_v")])
        control = np.column_stack([value("coast_control_u"), value("coast_control_v")])
        used = self.values["bay_used"]
        bh = self.bay_bed+value("bay_control_level")[used]
        bu = np.column_stack([value("bay_control_u")[used], value("bay_control_v")[used]])
        if np.min(h) < .1 or np.min(bh[self.bay_edges]) < .1 or not all(np.isfinite(x).all() for x in [h, u, control, bh, bu]):
            raise ValueError("Fully wet finite fields required")
        return h, u, control, bh, bu

    def edge_points(self, ids, owners, s):
        nodes = self.tri[owners]
        aa = np.argmax(nodes == self.edges[ids, :1], axis=1)
        bb = np.argmax(nodes == self.edges[ids, 1:], axis=1)
        return np.eye(3)[aa, None]*(1-s[None, :, None])+np.eye(3)[bb, None]*s[None, :, None]

    def edge_transport(self, psi, ids, owners, s):
        points = self.edge_points(ids, owners, s)
        q, dq = self.oracle.transport(psi, np.repeat(owners, len(s)), points.reshape(-1, 3))
        return q.reshape(len(ids), len(s), 2), dq.reshape(len(ids), len(s), 2, 2)

    def evaluate(self, fields, psi):
        h, u, control, bh, bu = fields
        cells = np.repeat(np.arange(len(self.tri)), 6)
        q, dq = self.oracle.transport(psi, cells, np.tile(P2_POINTS, (len(self.tri), 1)))
        q, dq = q.reshape(-1, 6, 2), dq.reshape(-1, 6, 2, 2)
        hp = h[self.tri] @ P2_POINTS.T
        up = np.einsum("civ,pi->cpv", u[self.tri], P2_POINTS)
        gh, gu = self.gradient(h), self.gradient(u)
        vn = coefficients(up*hp[..., None]+q)
        gn = coefficients(gu[:, None]*hp[..., None, None]**2+dq*hp[..., None, None]-q[..., :, None]*gh[:, None, None, :])
        hd, h2d = coefficients(hp), coefficients(hp*hp)
        if min(hd.min(), h2d.min()) <= 0:
            raise ValueError("Positive Bernstein denominator required")
        speed = float(np.linalg.norm(vn/hd[..., None], axis=2).max())
        gradient = float(np.linalg.norm(gn/h2d[..., None, None], axis=(2, 3)).max())
        reference_speed = float(np.linalg.norm(control, axis=1).max())
        reference_gradient = float(np.linalg.norm(self.gradient(control), axis=(1, 2)).max())
        fractions = np.array([0., .5, 1.])
        left, _ = self.edge_transport(psi, self.interior, self.left[self.interior], fractions)
        right, _ = self.edge_transport(psi, self.interior, self.right, fractions)
        tangent = np.sum((left-right)*self.tangent[self.interior, None], axis=2)
        tangent = np.column_stack([tangent[:, 0], 2*tangent[:, 1]-(tangent[:, 0]+tangent[:, 2])/2, tangent[:, 2]])
        he = h[self.edges[self.interior]]
        tangent_h = np.column_stack([he[:, 0], he.mean(axis=1), he[:, 1]])
        tangent_bound = float(np.max(abs(tangent)/tangent_h))
        s, w = np.polynomial.legendre.leggauss(5)
        s, w = (s+1)/2, w/2
        left, dl = self.edge_transport(psi, np.arange(len(self.edges)), self.left, s)
        right, _ = self.edge_transport(psi, self.interior, self.right, s)
        trace = np.sum(left*self.normal[:, None], axis=2)
        other_trace = np.sum(right*self.normal[self.interior, None], axis=2)
        flux = (trace @ w)*self.sign
        first = (trace @ (w*(2*s-1)))*self.sign
        cell_flux = np.bincount(self.left, weights=flux, minlength=len(self.tri))
        cell_flux += np.bincount(self.right, weights=-(other_trace @ w)*self.sign[self.interior], minlength=len(self.tri))
        def edge_values(value, edges):
            return value[edges[:, 0], None]*(1-s.reshape((1, -1)+((1,) if value.ndim == 2 else ())))+value[edges[:, 1], None]*s.reshape((1, -1)+((1,) if value.ndim == 2 else ()))
        ch, cu = edge_values(h, self.edges[self.join]), edge_values(u, self.edges[self.join])
        dh, du = edge_values(bh, self.bay_edges), edge_values(bu, self.bay_edges)
        normal = self.normal[self.join]*self.sign[self.join, None]
        target = np.sum((dh[..., None]*du-ch[..., None]*cu)*normal[:, None], axis=2)
        m0, m1 = target @ w, target @ (w*(2*s-1))
        errors = {"cell_added_flux_m3_s": float(abs(cell_flux).max()), "join_flux_residual_m3_s": float(abs(flux[self.join]-m0).max()),
                  "join_first_moment_residual_m3_s": float(abs(first[self.join]-m1).max()),
                  "shore_added_flux_m3_s": float(abs(flux[self.land]).max()), "shore_added_normal_trace_m3_s": float(abs(trace[self.land]).max()),
                  "interior_normal_jump_m3_s": float(abs(trace[self.interior]-other_trace).max()),
                  "cell_added_divergence_volume_m3_s": float(abs(np.trace(dl, axis1=2, axis2=3)*self.area[self.left, None]).max()),
                  "boundary_added_net_m3_s": float(abs(flux[self.boundary].sum()))}
        gates = {"flux": max(v for k, v in errors.items() if k != "join_first_moment_residual_m3_s") <= .01,
                 "first_moment": errors["join_first_moment_residual_m3_s"] <= .01,
                 "speed": speed/reference_speed <= 2, "gradient": gradient/reference_gradient <= 2, "tangent_jump": tangent_bound/reference_speed <= 1}
        return {"bernstein_speed_bound_m_s": speed, "bernstein_gradient_bound_s_inv": gradient,
                "bernstein_tangent_jump_bound_m_s": tangent_bound, "control_max_speed_m_s": reference_speed,
                "control_max_gradient_s_inv": reference_gradient, "errors": errors, "gates": gates}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("candidate", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    result = json.loads((a.candidate/"results.json").read_text())
    declaration = json.loads((a.candidate/"declaration.json").read_text())
    if not result["completed"] or not result["all_gates_pass"] or result.get("solver_failures"):
        raise ValueError("Candidate has not passed producer construction gates")
    expected_count = 1345 if result["support"] == "full" else 16
    if len(result["rows"]) != expected_count:
        raise ValueError("Incomplete declared screen")
    audit = Audit(a.source)
    if sha(audit.source) != declaration["plan"]["input_sha256"]:
        raise ValueError("Frozen series identity failed")
    if result["plan_sha256"] != declaration["plan_sha256"]:
        raise ValueError("Producer plan identity changed")
    for name in ["bay", "coast"]:
        if sha(audit.paths[name]) != result["geometry_sha256"][name]:
            raise ValueError("Producer geometry identity changed")
    specification = declaration["plan"]
    hours = range(337) if result["support"] == "full" else specification["development"]["hour_indices"]
    intervals = range(336) if result["support"] == "full" else specification["development"]["interval_indices"]
    expected = {(i, 0.) for i in hours} | {(i, f) for i in intervals for f in [.25, .5, .75]}
    actual = [(row["hour_index"], row["fraction"]) for row in result["rows"]]
    if len(actual) != len(set(actual)) or set(actual) != expected:
        raise ValueError("Declared time screen changed or duplicated")
    for row in result["rows"]:
        if row["time"] != audit.values["t"][row["hour_index"]]+3600*row["fraction"]:
            raise ValueError("Coefficient clock changed")
    report = {"pass": True, "rows": [], "support": result["support"], "producer_results_sha256": sha(a.candidate/"results.json"),
              "plan_sha256": result["plan_sha256"], "sources": {str(p): sha(p) for p in [Path(__file__), Path(__file__).resolve().parents[1]/"coastal_current_contest/cubic_sampler.py", Path(__file__).resolve().parents[1]/"coastal_current_contest/sampler.py"]},
              "inputs": {k: {"path": str(p), "sha256": sha(p)} for k, p in audit.paths.items()}, "coefficients": {},
              "scope": "Independent Cartesian polynomial reconstruction; continuous spatial Bernstein bounds and exact flux checks at the same declared times. Not continuous-time certification, native admission or observation skill."}
    cache = {}

    def coefficient(kind, index, name):
        path = a.candidate/"tasks"/f"{kind}-{index:03d}"/"solution.npz"
        if path not in cache:
            with np.load(path) as z:
                cache[path] = np.asarray(z[name], float)
            report["coefficients"][str(path)] = sha(path)
        return cache[path]

    packed_hours, packed_intervals = set(), set()
    for path in sorted(a.candidate.glob("coefficients-*.npz")):
        report["coefficients"][str(path)] = sha(path)
        with np.load(path) as z:
            if not np.array_equal(z["edges"], audit.edges):
                raise ValueError("Serialized coefficient edge layout changed")
            for index, psi in zip(z["hour_indices"], z["psi"], strict=True):
                if int(index) in packed_hours or not np.array_equal(psi, coefficient("hour", int(index), "psi")):
                    raise ValueError("Serialized endpoint differs or duplicates")
                packed_hours.add(int(index))
            for index, bubble in zip(z["interval_indices"], z["bubble"], strict=True):
                if int(index) in packed_intervals or not np.array_equal(bubble, coefficient("interval", int(index), "bubble")):
                    raise ValueError("Serialized bubble differs or duplicates")
                packed_intervals.add(int(index))
    needed_hours = set(hours) | set(intervals) | {i+1 for i in intervals}
    if packed_hours != needed_hours or packed_intervals != set(intervals):
        raise ValueError("Serialized temporal support incomplete")

    for row in result["rows"]:
        index, fraction = row["hour_index"], row["fraction"]
        parts = [coefficient("hour", index, "psi")]
        if fraction:
            parts += [coefficient("hour", index+1, "psi"), coefficient("interval", index, "bubble")]
        out = {"label": row["label"], "hour_index": index, "fraction": fraction}
        for mode in ["float64", "serialized_hi_lo"]:
            values = [decode(p) for p in parts] if mode == "serialized_hi_lo" else parts
            psi = values[0] if not fraction else (1-fraction)*values[0]+fraction*values[1]+4*fraction*(1-fraction)*values[2]
            checked = audit.evaluate(audit.fields(index, fraction), psi)
            for name in ["bernstein_speed_bound_m_s", "bernstein_gradient_bound_s_inv", "bernstein_tangent_jump_bound_m_s", "control_max_speed_m_s", "control_max_gradient_s_inv"]:
                if not np.isclose(checked[name], row[mode][name], rtol=1e-8, atol=1e-9):
                    raise ValueError("Independent bound differs at "+row["label"]+"/"+mode+"/"+name)
            checked["producer_bounds_agree"] = True
            out[mode] = checked
            report["pass"] &= all(checked["gates"].values())
        report["rows"].append(out)
    write(a.out/"audit.json", report)
    admission = {**result, "independent_continuous_pass": report["pass"], "independent_audit_sha256": sha(a.out/"audit.json"),
                 "native_candidate_eligible": False, "promotion_forbidden": True,
                 "independent_scope": report["scope"]}
    write(a.out/"admission.json", admission)
    print(json.dumps({"pass": report["pass"], "rows": len(report["rows"]), "support": report["support"]}), flush=True)
    if not report["pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
