"""Independent E3 audit: linear solves and Gaussian integration, no producer imports.

Only reads the frozen source/input/results; writes a distinct review directory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def statistics(value):
    value = np.asarray(value, float)
    return {
        "max_abs": float(np.max(np.abs(value), initial=0)),
        "rms": float(np.sqrt(np.mean(value**2))) if value.size else 0.0,
    }


class Mesh:
    def __init__(self, geometry):
        self.xy = np.column_stack((geometry["x"], geometry["y"])).astype(float)
        self.tri = np.asarray(geometry["triangles"], int)
        self.bed = np.asarray(geometry["depth_m"], float)
        vertices = self.xy[self.tri]
        self.matrix = vertices[:, 1:] - vertices[:, :1]
        self.area = np.linalg.det(self.matrix) / 2
        assert np.all(self.area > 0), "Native geometry requires CCW triangles"
        step = np.roll(vertices, -1, axis=1) - vertices
        self.cell_normals = np.stack((step[..., 1], -step[..., 0]), axis=-1)
        self.owners = {}
        for cell, row in enumerate(self.tri):
            for a, b in zip(row, np.roll(row, -1)):
                key = tuple(sorted((int(a), int(b))))
                self.owners.setdefault(key, []).append((cell, 1 if a < b else -1))
        assert all(len(v) in (1, 2) for v in self.owners.values())
        self.edges = np.array(sorted(self.owners), int)
        self.lookup = {tuple(e): i for i, e in enumerate(self.edges)}
        self.boundary = np.array(
            [i for i, e in enumerate(self.edges) if len(self.owners[tuple(e)]) == 1]
        )
        self.interior = np.array(
            [i for i, e in enumerate(self.edges) if len(self.owners[tuple(e)]) == 2]
        )
        ds = self.xy[self.edges[:, 1]] - self.xy[self.edges[:, 0]]
        self.normals = np.column_stack((ds[:, 1], -ds[:, 0]))
        self.length = np.linalg.norm(ds, axis=1)
        self.tangents = ds / self.length[:, None]
        self.owner = np.array([self.owners[tuple(e)][0][0] for e in self.edges])
        self.sign = np.array([self.owners[tuple(e)][0][1] for e in self.edges])
        self.neighbor = np.array(
            [self.owners[tuple(self.edges[i])][1][0] for i in self.interior]
        )

    def indices(self, edges):
        return np.array([self.lookup[tuple(sorted(e))] for e in edges], int)

    def gradient(self, scalar):
        z = np.asarray(scalar)[self.tri]
        rhs = z[:, 1:] - z[:, :1]
        return np.linalg.solve(self.matrix, rhs[..., None])[..., 0]

    def added_transport(self, psi):
        gradient = self.gradient(psi)
        return np.column_stack((gradient[:, 1], -gradient[:, 0]))


def gaussian_flux(xy, edges, signs, depth, velocity):
    """Two Gauss points integrate the represented quadratic H*u exactly."""
    a, b = np.asarray(edges).T
    direction = xy[b] - xy[a]
    normal = (
        np.column_stack((direction[:, 1], -direction[:, 0]))
        * np.asarray(signs)[:, None]
    )
    result = np.zeros(len(a))
    for fraction in (0.5 - 0.5 / np.sqrt(3), 0.5 + 0.5 / np.sqrt(3)):
        h = (1 - fraction) * depth[a] + fraction * depth[b]
        u = (1 - fraction) * velocity[a] + fraction * velocity[b]
        result += 0.5 * h * np.sum(u * normal, axis=1)
    return result


def constrained_groups(n, edges):
    """Union-find independent of the producer's boundary lifting graph."""
    parent = np.arange(n)

    def root(k):
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    for a, b in edges:
        a, b = root(a), root(b)
        parent[b] = a
    return np.unique([root(i) for i in range(n)], return_inverse=True)[1]


class Comparisons:
    def __init__(self):
        self.count = 0
        self.maximum_absolute_difference = 0.0
        self.failures = []

    def check(self, label, observed, expected, atol=1e-6, rtol=1e-11):
        self.count += 1
        delta = abs(float(observed) - float(expected))
        self.maximum_absolute_difference = max(self.maximum_absolute_difference, delta)
        if (
            not np.isfinite(delta) or delta > atol + rtol * abs(float(expected))
        ) and len(self.failures) < 100:
            self.failures.append(
                {
                    "label": label,
                    "independent": float(observed),
                    "retained": float(expected),
                    "difference": delta,
                }
            )

    def stats(self, label, value, expected):
        actual = statistics(value)
        for key in actual:
            self.check(label + "." + key, actual[key], expected[key])
        return actual


def run(input_root, result_root, source_root, output):
    import resource

    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    result_path = result_root / "results.json"
    coefficient_path = result_root / "coefficients.npz"
    declaration_path = result_root / "declaration.json"
    retained = json.loads(result_path.read_text(encoding="utf-8"))
    declaration = json.loads(declaration_path.read_text(encoding="utf-8"))
    series_path = input_root / declaration["parent_plan"]["input"]["relative_path"]
    geometry_folder = series_path.parent / "branches/control/geometry"
    coast_path, bay_path = geometry_folder / "coast.json", geometry_folder / "bay.json"
    assert (
        sha(series_path)
        == retained["input_sha256"]
        == declaration["parent_plan"]["input"]["sha256"]
    )
    assert sha(coefficient_path) == retained["coefficients_sha256"]
    assert sha(coast_path) == retained["geometry_sha256"]["coast"]
    assert sha(bay_path) == retained["geometry_sha256"]["bay"]
    source_hashes = {}
    for name, digest in declaration["source_sha256"].items():
        path = source_root / "tools/validation/coastal_flux_e3" / name
        assert sha(path) == digest, str(path)
        source_hashes[name] = digest
    with np.load(series_path) as z:
        used = z["bay_used"]
        fields = {
            k: z[k].astype(float)
            for k in (
                "coast_control_u",
                "coast_control_v",
                "coast_control_level",
                "bay_control_u",
                "bay_control_v",
                "bay_control_level",
            )
        }
        times = z["t"].astype(np.int64)
    with np.load(coefficient_path) as z:
        psi, bubble = z["psi"], z["bubble"]
        assert np.array_equal(z["t"], times)
    assert np.isfinite(psi).all() and np.isfinite(bubble).all()
    assert (
        len(times) == 337 and np.all(np.diff(times) == 3600) and np.all(bubble[-1] == 0)
    )

    def packed(values):
        high = values.astype(np.float32)
        low = (values - high.astype(float)).astype(np.float32)
        return high.astype(float) + low.astype(float)

    encoded_psi, encoded_bubble = packed(psi), packed(bubble)
    coast_geo, bay_geo = (
        json.loads(p.read_text(encoding="utf-8")) for p in (coast_path, bay_path)
    )
    coast, bay = Mesh(coast_geo), Mesh(bay_geo)
    join = coast.indices(coast_geo["edges"]["bay"])
    opened = coast.indices(coast_geo["edges"]["open"])
    shore = np.setdiff1d(coast.boundary, np.r_[join, opened])

    def physical_key(mesh, edge):
        return tuple(sorted(map(tuple, mesh.xy[edge])))

    donor = {
        physical_key(bay, bay.edges[k]): k
        for k in bay.indices(bay_geo["edges"]["coast"])
    }
    bay_join = np.array([donor[physical_key(coast, coast.edges[k])] for k in join])
    assert len(join) == len(donor) == 66
    comparison = Comparisons()
    maxima = {
        k: 0.0
        for k in (
            "cell",
            "join",
            "shore",
            "internal",
            "global",
            "stationarity_absolute",
            "stationarity_relative",
        )
    }
    gate_disagreements = []
    gates = declaration["parent_plan"]["gates"]
    expected_points = [
        (i, f)
        for i in range(337)
        for f in ([0.0, 0.25, 0.5, 0.75] if i < 336 else [0.0])
    ]
    assert [
        (r["hour_index"], r["fraction"]) for r in retained["rows"]
    ] == expected_points
    assert (
        retained["declared_points"] == len(expected_points) == 1345
        and not retained["coefficient_failures"]
    )
    # Independent test of energy stationarity under every allowed constant-on-
    # constraint-group perturbation. No producer solve or stiffness is imported.
    groups = constrained_groups(len(coast.xy), coast.edges[np.r_[join, shore]])
    basis = np.empty((len(coast.tri), 3, 2))
    eye = np.broadcast_to(np.eye(2), coast.matrix.shape)
    inverse = np.linalg.solve(coast.matrix, eye)
    basis[:, 1:] = inverse.transpose(0, 2, 1)
    basis[:, 0] = -basis[:, 1:].sum(axis=1)
    weight = coast.area / coast.bed[coast.tri].mean(axis=1)
    sample_weights = np.array(
        [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
            [0.5, 0.5, 0],
            [0.5, 0, 0.5],
            [0, 0.5, 0.5],
            [1 / 3, 1 / 3, 1 / 3],
        ]
    )
    pass_rows = 0
    for row in retained["rows"]:
        i, fraction = row["hour_index"], row["fraction"]
        comparison.check(
            f"{i}/{fraction}/time",
            row["time"],
            times[i] + 3600 * fraction,
            atol=0,
            rtol=0,
        )

        def at(name, index=i, alpha=fraction):
            v = fields[name]
            return (
                v[index]
                if alpha == 0
                else v[index] * (1 - alpha) + v[index + 1] * alpha
            )

        h = coast.bed + at("coast_control_level")
        u = np.column_stack((at("coast_control_u"), at("coast_control_v")))
        bh = bay.bed + at("bay_control_level")[used]
        bu = np.column_stack((at("bay_control_u")[used], at("bay_control_v")[used]))
        assert min(h.min(), bh[bay.edges[bay_join]].min()) >= 0.1
        target = -gaussian_flux(bay.xy, bay.edges[bay_join], bay.sign[bay_join], bh, bu)
        target -= gaussian_flux(coast.xy, coast.edges[join], coast.sign[join], h, u)
        row_pass = True
        for mode, pp, bb in (
            ("float64", psi, bubble),
            ("serialized_hi_lo", encoded_psi, encoded_bubble),
        ):
            values = (
                pp[i]
                if fraction == 0
                else pp[i] * (1 - fraction)
                + pp[i + 1] * fraction
                + 4 * fraction * (1 - fraction) * bb[i]
            )
            q = coast.added_transport(values)
            cell = np.sum(coast.cell_normals * q[:, None], axis=(1, 2))
            exterior = np.sum(q[coast.owner] * coast.normals, axis=1) * coast.sign
            jump = q[coast.owner[coast.interior]] - q[coast.neighbor]
            normal_jump = np.sum(jump * coast.normals[coast.interior], axis=1)
            tangent_jump = np.abs(
                np.sum(jump * coast.tangents[coast.interior], axis=1)
            ) / h[coast.edges[coast.interior]].min(axis=1)
            data = row[mode]
            prefix = f"{i}/{fraction}/{mode}/"
            vectors = {
                "cell": cell,
                "join": exterior[join] - target,
                "shore": exterior[shore],
                "internal": normal_jump,
            }
            fields_by_name = {
                "cell": "cell_added_flux_m3_s",
                "join": "join_flux_residual_m3_s",
                "shore": "shore_added_flux_m3_s",
                "internal": "interior_normal_jump_m3_s",
            }
            for key, vector in vectors.items():
                comparison.stats(prefix + key, vector, data[fields_by_name[key]])
                maxima[key] = max(maxima[key], float(np.max(np.abs(vector), initial=0)))
            total = float(exterior[coast.boundary].sum())
            maxima["global"] = max(maxima["global"], abs(total))
            for key, value in (
                ("boundary_added_net_m3_s", total),
                ("open_added_m3_s", exterior[opened].sum()),
                ("join_added_m3_s", exterior[join].sum()),
            ):
                comparison.check(prefix + key, value, data[key])
            grad_u = np.stack([coast.gradient(u[:, k]) for k in range(2)], axis=1)
            grad_h = coast.gradient(h)
            h_limits = np.column_stack(
                (h[coast.tri].min(axis=1), h[coast.tri].max(axis=1))
            )
            grad_new = (
                grad_u[:, None]
                - q[:, None, :, None]
                * grad_h[:, None, None, :]
                / h_limits[:, :, None, None] ** 2
            )
            gradient_ratio = (
                np.linalg.norm(grad_new, axis=(2, 3)).max()
                / np.linalg.norm(grad_u, axis=(1, 2)).max()
            )
            local_h = np.einsum("sn,tn->ts", sample_weights, h[coast.tri])
            local_u = np.einsum("sn,tnv->tsv", sample_weights, u[coast.tri])
            speed0 = np.linalg.norm(u, axis=1).max()
            speed_ratio = (
                np.linalg.norm(
                    local_u + q[:, None, :] / local_h[:, :, None], axis=2
                ).max()
                / speed0
            )
            tangent_ratio = tangent_jump.max() / speed0
            for key, value in (
                ("sampled_max_speed_ratio", speed_ratio),
                ("max_gradient_ratio", gradient_ratio),
                ("max_tangent_jump_over_control_max_speed", tangent_ratio),
            ):
                comparison.check(prefix + key, value, data[key])
            independent_gates = {
                "flux": max(
                    abs(total),
                    *(np.max(np.abs(v), initial=0) for v in vectors.values()),
                )
                <= gates["absolute_flux_residual_m3_s"],
                "speed": speed_ratio <= gates["maximum_speed_over_control"],
                "gradient": gradient_ratio
                <= gates["maximum_within_cell_gradient_over_control"],
                "tangent_jump": tangent_ratio
                <= gates["maximum_interior_tangential_jump_over_control_max_speed"],
            }
            independent_gates = {
                key: bool(value) for key, value in independent_gates.items()
            }
            if independent_gates != data["gates"]:
                gate_disagreements.append(
                    {
                        "point": prefix,
                        "independent": independent_gates,
                        "retained": data["gates"],
                    }
                )
            row_pass = row_pass and all(independent_gates.values())
            if mode == "float64":
                gradient = coast.gradient(values)
                local = 2 * weight[:, None] * np.einsum("tij,tj->ti", basis, gradient)
                nodal = np.bincount(
                    coast.tri.ravel(), weights=local.ravel(), minlength=len(coast.xy)
                )
                stationarity = np.bincount(groups, weights=nodal)
                maximum = float(np.max(np.abs(stationarity), initial=0))
                maxima["stationarity_absolute"] = max(
                    maxima["stationarity_absolute"], maximum
                )
                maxima["stationarity_relative"] = max(
                    maxima["stationarity_relative"],
                    maximum / max(1.0, float(np.abs(local).sum())),
                )
            else:
                # Independent absolute continuity from local Gaussian edge
                # integrals rather than the producer's product-rule formula.
                local_edges = np.stack(
                    (coast.tri, np.roll(coast.tri, -1, axis=1)), axis=-1
                ).reshape(-1, 2)
                local_flux = (
                    gaussian_flux(
                        coast.xy, local_edges, np.ones(len(local_edges)), h, u
                    )
                    .reshape(-1, 3)
                    .sum(axis=1)
                )
                slope = (
                    fields["coast_control_level"][min(i, 335) + 1]
                    - fields["coast_control_level"][min(i, 335)]
                ) / 3600
                before = local_flux / coast.area + slope[coast.tri].mean(axis=1)
                after = before + cell / coast.area
                absolute = row["absolute_continuity"]
                for name, v in (("control", before), ("E3", after)):
                    measures = {
                        "area_weighted_rms_m_s": np.sqrt(
                            np.dot(coast.area, v * v) / coast.area.sum()
                        ),
                        "max_abs_m_s": np.max(np.abs(v)),
                        "net_volume_residual_m3_s": np.dot(coast.area, v),
                    }
                    for key, value in measures.items():
                        comparison.check(
                            prefix + "continuity/" + name + "/" + key,
                            value,
                            absolute[name][key],
                        )
                boundary = gaussian_flux(
                    coast.xy,
                    coast.edges[coast.boundary],
                    coast.sign[coast.boundary],
                    h,
                    u,
                ).sum()
                theorem = float(local_flux.sum() - boundary)
                comparison.check(
                    prefix + "absolute_theorem",
                    theorem,
                    absolute["control_divergence_theorem_error_m3_s"],
                )
                assert abs(theorem) <= 0.01
        if row_pass != row["passed"]:
            gate_disagreements.append({"point": [i, fraction], "row_pass": row_pass})
        pass_rows += int(row_pass)
    comparison.check(
        "passed_points", pass_rows, retained["passed_points"], atol=0, rtol=0
    )
    eligible = pass_rows == 1345 and not retained["coefficient_failures"]
    assert eligible == retained["native_candidate_eligible"]
    answer = {
        "schema": 1,
        "completed": True,
        "passed": not comparison.failures and not gate_disagreements,
        "scope": "All1345 times, both coefficient precision modes; independent flux, absolute-continuity and engineering-gate checks. No new candidate, observation score or production action.",
        "created_utc": datetime.now(UTC).isoformat(),
        "points": 1345,
        "precision_panels": 2690,
        "scalar_comparisons": comparison.count,
        "maximum_absolute_scalar_difference": comparison.maximum_absolute_difference,
        "failures": comparison.failures,
        "gate_disagreements": gate_disagreements,
        "candidate_eligible": eligible,
        "maximum_independently_computed_residuals": maxima,
        "absolute_tolerance": 1e-6,
        "relative_tolerance": 1e-11,
        "source_hashes": source_hashes,
        "input_hashes": {
            str(p): sha(p)
            for p in (
                series_path,
                coast_path,
                bay_path,
                coefficient_path,
                result_path,
                declaration_path,
            )
        },
        "audit_source_sha256": sha(Path(__file__)),
        "elapsed_s": time.monotonic() - start,
        "peak_rss_KiB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "limitations": [
            "Stationarity is a separate diagnostic; no outcome-derived acceptance threshold.",
            "Native FDF byte decoding/point sampler parity belongs to the separate native audit.",
            "This preserves baseline continuity errors and does not establish forecast skill.",
        ],
    }
    (output / "independent-audit.json").write_text(
        json.dumps(answer, indent=2) + "\n", encoding="utf-8"
    )
    return answer


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("input-root", "result-root", "source-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        answer = run(args.input_root, args.result_root, args.source_root, args.output)
    except Exception as error:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / "failed.json").write_text(
            json.dumps({"error": str(error), "type": type(error).__name__}, indent=2)
            + "\n",
            encoding="utf-8",
        )
        raise
    print(
        json.dumps(
            {
                k: answer[k]
                for k in (
                    "passed",
                    "points",
                    "scalar_comparisons",
                    "maximum_absolute_scalar_difference",
                    "candidate_eligible",
                    "elapsed_s",
                )
            }
        )
    )
    if not answer["passed"]:
        raise SystemExit(1)
