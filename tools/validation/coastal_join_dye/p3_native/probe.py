"""Prepare true cubic companion fields and compare actual native point samples.

The spatial oracle reconstructs a Cartesian cubic; native code differentiates
Bernstein controls. Base/view bytes are decoded from the actual FDF payloads.
This does not score observations or run particles and cannot admit deployment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CONTEST = HERE.parents[1] / "coastal_current_contest"
sys.path.insert(0, str(CONTEST))
from cubic_sampler import CubicSampler
from score_candidate import admission, decoded


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value):
    Path(path).write_text(
        json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n"
    )


def main():
    import fdmr_py

    parser = argparse.ArgumentParser(description=__doc__)
    for key in ["candidate", "independent", "controls", "binary", "out"]:
        parser.add_argument(key, type=Path)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    began = time.monotonic()
    plan = json.loads((CONTEST / "plan.json").read_text())
    contract = json.loads((CONTEST / "candidate-canonical-contract.json").read_text())
    binding = admission(args.candidate, args.independent, contract, plan)
    if sha(args.controls / "results.json") != contract["controls_results_sha256"]:
        raise ValueError("Frozen radar point support changed")
    identity = json.loads(subprocess.check_output([str(args.binary), "--identity"]))
    if (
        identity.get("research_cubic_sampler") is not True
        or identity.get("query_schema") != 1
    ):
        raise ValueError("Exact cubic native query implementation required")
    geo = json.loads(Path(plan["frozen_inputs"]["geometry"]["path"]).read_text())
    with np.load(plan["frozen_inputs"]["series"]["path"]) as z:
        clock = z["t"]
        original = {
            key: z["coast_raw_" + key]
            for key in ["u", "v", "level", "u_views", "v_views"]
        }
    raw = {key: np.asarray(value, np.float32) for key, value in original.items()}
    serialization_error = {
        key: float(np.max(abs(np.asarray(original[key], float) - raw[key])))
        for key in raw
    }
    endpoints, intervals, edges = {}, {}, None
    for name, expected in binding["verified_coefficient_files"].items():
        path = args.candidate / name
        if sha(path) != expected:
            raise ValueError("Certified coefficient changed")
        with np.load(path) as z:
            if edges is not None and not np.array_equal(edges, z["edges"]):
                raise ValueError("Coefficient topology changed")
            edges = z["edges"]
            for key, field, target in [
                ("hour_indices", "psi", endpoints),
                ("interval_indices", "bubble", intervals),
            ]:
                for index, value in zip(z[key], z[field], strict=True):
                    if int(index) in target:
                        raise ValueError("Duplicate coefficient row")
                    target[int(index)] = value
    if set(endpoints) != set(range(337)) or set(intervals) != set(range(336)):
        raise ValueError("Full candidate support required")
    psi = np.array([endpoints[i] for i in range(337)])
    bubble = np.vstack(
        [np.array([intervals[i] for i in range(336)]), np.zeros(psi.shape[1])]
    )
    paths, fields = {name: [] for name in ["days", "views", "cubic"]}, {}
    for name in paths:
        (args.out / name).mkdir()
    for start in range(0, 337, 24):
        end = min(start + 24, 337)
        for kind, path_list in paths.items():
            target = args.out / kind / f"hours-{start:03d}.fdf"
            n, layers, dims = (
                (psi.shape[1], 1, 2)
                if kind == "cubic"
                else (
                    len(geo["x"]),
                    2 if kind == "views" else 1,
                    3 if kind == "views" else 2,
                )
            )
            values = {}
            if kind == "cubic":
                for key, source in [("cubic_psi", psi), ("cubic_bubble", bubble)]:
                    high = source[start:end].astype(np.float32)
                    low = (source[start:end] - high.astype(float)).astype(np.float32)
                    values[key + "_hi"], values[key + "_lo"] = high, low
                units = {name: "m3/s" for name in values}
            elif kind == "views":
                values = {key: raw[key + "_views"][start:end] for key in ["u", "v"]}
                units = {name: "m/s" for name in values}
            else:
                values = {key: raw[key][start:end] for key in ["u", "v", "level"]}
                units = {"u": "m/s", "v": "m/s", "level": "m"}
            fdmr_py.write_field_file(
                str(target),
                "coast",
                dims,
                n,
                layers,
                end - start,
                int(clock[start]),
                3600,
                [
                    (name, units[name], False, value.ravel().tolist())
                    for name, value in values.items()
                ],
            )
            back = fdmr_py.read_field_file(str(target))
            for name, _, values_back in back[7]:
                np.testing.assert_array_equal(
                    np.asarray(values_back, np.float32), values[name].ravel()
                )
            path_list.append(str(target))
            fields[str(target)] = sha(target)
    samples = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
            [0.5, 0.5, 0.0],
            [0.0, 0.5, 0.5],
            [0.5, 0.0, 0.5],
            [1 / 3] * 3,
            [0.2, 0.3, 0.5],
        ]
    )
    nt = len(geo["triangles"])
    subset = np.unique(np.r_[np.arange(0, nt, 37), nt - 1])
    with np.load(args.controls / "restored-pairs/locations.npz") as z:
        radar_ids, radar_weights = z["triangle_id"], z["weight"]
    groups = {
        "all_triangles": (np.repeat(np.arange(nt), 8), np.tile(samples, (nt, 1))),
        "every37_and_final": (np.repeat(subset, 8), np.tile(samples, (len(subset), 1))),
        "all_radar_locations": (radar_ids, radar_weights),
    }
    development = sorted(
        {float(i) for i in [0, 72, 168, 336]}
        | {i + f for i in [0, 72, 168, 335] for f in [0.25, 0.5, 0.75]}
    )
    batches = []
    for group, hours in [
        ("all_triangles", development),
        ("every37_and_final", np.arange(1345) / 4),
        ("all_radar_locations", np.arange(336)),
    ]:
        for hour in hours:
            for view in ["mean", "surface", "bed"]:
                batches.append(
                    {
                        "time": float(clock[0] + hour * 3600),
                        "view": view,
                        "group": group,
                    }
                )
    spec = {
        "geometry": geo,
        "start": int(clock[0]),
        **paths,
        "groups": [
            {"id": key, "triangles": ids.tolist(), "weights": weights.tolist()}
            for key, (ids, weights) in groups.items()
        ],
        "batches": batches,
    }
    spec_path = args.out / "native-query.json"
    write(spec_path, spec)
    preparation = {
        "binding": binding,
        "runtime_identity": identity,
        "binary_sha256": sha(args.binary),
        "fields": fields,
        "query_spec_sha256": sha(spec_path),
        "source_sha256": sha(__file__),
        "raw_F32_max_abs_error": serialization_error,
        "sample_groups": {key: len(ids) for key, (ids, _) in groups.items()},
        "batches": len(batches),
        "terminal_bubble_is_zero": bool(np.all(bubble[-1] == 0)),
        "candidate_plan_sha256": contract["candidate_plan_sha256"],
    }
    write(args.out / "preparation.json", preparation)
    if args.prepare_only:
        print(json.dumps(preparation | {"fields": len(fields)}), flush=True)
        return
    output = args.out / "native-values.f64"
    with (args.out / "native-query.log").open("wb") as log:
        subprocess.run(
            [str(args.binary), str(spec_path), str(output)],
            check=True,
            timeout=300,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
    count = sum(len(groups[batch["group"]][0]) for batch in batches)
    if output.stat().st_size != 24 * count:
        raise ValueError("Native query record count changed")
    native = np.memmap(output, dtype="<f8", mode="r", shape=(count, 3))
    sampler = CubicSampler(
        clock,
        np.column_stack([geo["x"], geo["y"]]),
        geo["triangles"],
        edges,
        geo["depth_m"],
        raw["level"],
        raw["u"].astype(float) + 1j * raw["v"].astype(float),
        decoded(psi),
        decoded(bubble[:-1]),
    )
    maximum, offset, rows = np.zeros(3), 0, []
    for batch in batches:
        ids, weights = groups[batch["group"]]
        view = batch["view"]
        vector = (
            None
            if view == "mean"
            else raw["u_views"][:, 0 if view == "surface" else 1].astype(float)
            + 1j * raw["v_views"][:, 0 if view == "surface" else 1].astype(float)
        )
        velocity, depth = sampler.at(batch["time"], ids, weights, view=vector)
        expected = np.column_stack([velocity.real, velocity.imag, depth])
        actual = native[offset : offset + len(ids)]
        error = np.max(abs(expected - actual), axis=0)
        if not np.isfinite(error).all():
            raise ValueError("Native query returned nonfinite values")
        maximum = np.maximum(maximum, error)
        rows.append(batch | {"max_absolute_error": error.tolist()})
        offset += len(ids)
    passed = bool(np.all(maximum <= 1e-9))
    write(
        args.out / "results.json",
        {
            "pass": passed,
            "queries": count,
            "max_absolute_error": maximum.tolist(),
            "tolerance": 1e-9,
            "preparation_sha256": sha(args.out / "preparation.json"),
            "native_output_sha256": sha(output),
            "native_output_bytes": output.stat().st_size,
            "rows": rows,
            "elapsed_s": time.monotonic() - began,
            "scope": __doc__,
            "native_particle_dye_admitted": False,
        },
    )
    print(
        json.dumps(
            {"pass": passed, "queries": count, "max_absolute_error": maximum.tolist()}
        ),
        flush=True,
    )
    if not passed:
        raise SystemExit(
            "Native cubic sampling differs from independent decoded-field oracle"
        )


if __name__ == "__main__":
    main()
