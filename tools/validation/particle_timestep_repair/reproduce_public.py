"""Recompute public replay scores from raw logs, without native model or forcing."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import tarfile

import numpy as np

MASS = ("in_water", "canal_in_water", "canal_exported", "network_to_sea", "mesh_to_sea", "exported", "diverted", "lost_at_join", "unsupported_at_join")
checks = 0


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compare(actual, expected, label):
    global checks
    if isinstance(expected, dict):
        if actual.keys() != expected.keys():
            raise ValueError("Different keys: "+label)
        for key, value in expected.items():
            compare(actual[key], value, label+"/"+key)
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError("Different support: "+label)
        for index, (a, b) in enumerate(zip(actual, expected, strict=True)):
            compare(a, b, label+f"/{index}")
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        if not np.isclose(actual, expected, atol=1e-10, rtol=1e-12):
            raise ValueError(f"Score differs {label}: {actual!r} versus {expected!r}")
        checks += 1
    elif actual != expected:
        raise ValueError(f"Value differs {label}: {actual!r} versus {expected!r}")
    else:
        checks += 1


def fractions(row):
    bay, coast = row["meshes"]
    g = row["golden_gate"]
    return {"current_outside_gate": (bay["in_water"]-bay["inside_mouth"]+coast["in_water"])/4096,
            "coast_current": coast["in_water"]/4096, "delta_current": row["networks"][0]["in_water"]/4096,
            "san_pablo_current": g["now_san_pablo"]/4096, "san_pablo_ever": g["ever_san_pablo"]/4096,
            "suisun_carquinez_current": g["now_suisun_carquinez"]/4096, "suisun_carquinez_ever": g["ever_suisun_carquinez"]/4096,
            "ever_exited": g["ever_exited"]/4096, "ever_returned": g["ever_returned"]/4096,
            "stored_fraction": sum(sum(m["diagnostics"]["stored_mass"]) for m in row["meshes"])/4096,
            "outer_model_loss": row["mesh_to_sea"]/4096, "bay_handed_mass": bay["handed_on"],
            "coast_handed_mass": coast["handed_on"], "network_handed_mass": row["networks"][0]["handed_on"]}


def contrast(a, b):
    values = np.array(a)-np.array(b)
    return {"time_mean_absolute": float(np.abs(values).mean()), "maximum_absolute": float(np.abs(values).max()),
            "mean_signed": float(values.mean()), "panels_signed": {str(h): float(values[h-1]) for h in (72, 168, len(values))}}


def points(a, b):
    left = {row[0]: row[1:] for row in a}
    right = {row[0]: row[1:] for row in b}
    shared = set(left).intersection(right)
    distances = [float(np.hypot(left[k][0]-right[k][0], left[k][1]-right[k][1])) for k in sorted(shared)]
    return {"paired_tags": len(shared), "left_only": len(set(left)-set(right)), "right_only": len(set(right)-set(left)),
            "mean_m": float(np.mean(distances)) if distances else None,
            "rms_m": float(np.sqrt(np.mean(np.square(distances)))) if distances else None,
            "max_m": max(distances) if distances else None}


def spatial(left, right):
    result = {}
    for name, mi in (("bay", 0), ("coast", 1)):
        centers, xq, yq, cc, snapshots = [], [], [], [], []
        for a, b in zip(left, right, strict=True):
            aa, bb = a[mi], b[mi]
            da, db = aa["diagnostics"], bb["diagnostics"]
            if da["wet_count"] > 0 and db["wet_count"] > 0:
                dx, dy = np.array(da["center_xy"])-db["center_xy"]
                centers.append(float(np.hypot(dx, dy)))
                xq.append(float(np.abs(np.array(aa["x_quantiles"])-bb["x_quantiles"]).mean()))
                yq.append(float(np.abs(np.array(da["y_quantiles"])-db["y_quantiles"]).mean()))
                xx, xy, yy = np.array(da["covariance_xy"])-db["covariance_xy"]
                cc.append(float(np.sqrt(xx*xx+2*xy*xy+yy*yy)))
            if da["snapshot"]:
                snapshots.append({"hour": aa["hour"], **points(da["tagged_xy"], db["tagged_xy"])})
        result[name] = {"common_wet_hours": len(centers), "total_hours": len(left),
                        "centroid_distance_mean_m": float(np.mean(centers)) if centers else None,
                        "centroid_distance_max_m": max(centers) if centers else None,
                        "x_quantile_distance_mean_m": float(np.mean(xq)) if xq else None,
                        "y_quantile_distance_mean_m": float(np.mean(yq)) if yq else None,
                        "covariance_frobenius_mean_m2": float(np.mean(cc)) if cc else None, "tagged_snapshots": snapshots}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--work", type=Path, required=True)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=False)
    evidence = args.evidence.resolve()
    work = args.work.resolve()
    manifest = json.loads((evidence/"manifest.json").read_text())
    for name, row in manifest["artifacts"].items():
        compare(digest(evidence/name), row["sha256"], "artifact/"+name)
    for item in manifest["archives"]:
        path = evidence/item["file"]
        compare(digest(path), item["sha256"], "archive/"+item["file"])
        with tarfile.open(path, "r:gz") as archive:
            names = archive.getnames()
            compare(names, item["files"], "archive-members")
            for member in archive.getmembers():
                if not member.isfile() or not (work/member.name).resolve().is_relative_to(work):
                    raise ValueError("Unsafe archive member")
            archive.extractall(work, filter="data")
    for name, row in manifest["files"].items():
        compare(digest(work/name), row["sha256"], "payload/"+name)
    template = json.loads((work/"common-spec-template.json").read_text())
    cases = json.loads((work/"public-cases.json").read_text())
    result = json.loads((evidence/"results.json").read_text())
    with gzip.open(evidence/"curves.json.gz", "rt", encoding="utf-8") as stream:
        compact_curves = json.load(stream)
    integrity = json.loads((evidence/"integrity-check.json").read_text())
    values, positions, raw_hashes, configs, metadata = {}, {}, {}, {}, {}
    hours = 0
    for entry in cases:
        case = entry["case"]
        compact = json.loads((work/entry["compact_spec"]).read_text())
        compare(digest(work/"common-spec-template.json"), compact["template_sha256"], "template")
        spec = dict(template)
        spec.update(compact["overrides"])
        encoded = (json.dumps(spec, separators=(",", ":"), allow_nan=False)+"\n").encode()
        compare(hashlib.sha256(encoded).hexdigest(), compact["original_spec_sha256"], "reconstructed-spec")
        compare(compact["original_spec_sha256"], case["sha256"], "case-spec")
        rows = [json.loads(line) for line in (work/entry["raw"]).read_text().splitlines()]
        compare(digest(work/entry["raw"]), entry["raw_sha256"], "raw-output")
        compare([r["hours"] for r in rows], list(range(1, case["duration_h"]+1)), "full-clock")
        spatial_rows = []
        for row in rows:
            compare(row["t"], spec["start"]+row["hours"]*3600, "absolute-clock")
            compare(row["released"], 4096, "release")
            compare(sum(row[k] for k in MASS), 4096, "mass-ledger")
            compare(row["accounted"], 4096, "native-ledger")
            compare(row["lost_at_join"]+row["unsupported_at_join"], 0, "join-ledger")
            compare(sum(m["in_water"] for m in row["meshes"])+sum(n["in_water"] for n in row["networks"]),
                    row["in_water"]+row["canal_in_water"], "per-reach-inventory")
            for mesh in row["meshes"]:
                compare(mesh["diagnostics"]["wet_count"], mesh["in_water"], "equal-unit-parcel-count")
            spatial_rows.append([{"hour": row["hours"], "x_quantiles": m["x_quantiles"], "diagnostics": m["diagnostics"]} for m in row["meshes"]])
        hours += len(rows)
        group, name = entry["group"], case["name"]
        raw_hashes[group, name] = entry["raw_sha256"]
        configs[group, name] = compact["original_spec_sha256"]
        if group == "primary":
            values[name] = [fractions(row) for row in rows]
            positions[name] = spatial_rows
            metadata[name] = case
    compare(len(values), 176, "full-primary-and-component-cohort")
    compare(sorted(compact_curves), sorted(values), "complete-public-curve-cohort")
    for name, rows in values.items():
        compare(compact_curves[name]["hours"], list(range(1, len(rows)+1)), "compact-curve-support")
        compare(compact_curves[name]["values"], rows, "compact-curves-against-raw-logs")
    for case in result["cases"]:
        vv = values[case["name"]]
        compare({str(h): vv[h-1] for h in (72, 168, len(vv))}, case["panels"], "case-panels")
        compare(max(row["stored_fraction"] for row in vv), case["max_stored_fraction"], "storage-maximum")
    for category in ("timestep_comparisons", "paired_repair_comparisons", "storage_on_off_comparisons"):
        for pair in result[category]:
            a, b = values[pair["left"]], values[pair["right"]]
            computed = {name: contrast([v[name] for v in a], [v[name] for v in b]) for name in pair["fractions"]}
            compare(computed, pair["fractions"], category)
            compare(spatial(positions[pair["left"]], positions[pair["right"]]), pair["spatial"], category+"/2D")
            if "failed_fraction_screens" in pair:
                compare([name for name, val in computed.items() if val["time_mean_absolute"] > .005], pair["failed_fraction_screens"], "retained-failures")
    for panel in result["three_seed_mean_timestep_comparisons"]:
        curves = []
        for step in panel["steps_s"]:
            names = [name for name, case in metadata.items() if case["branch"] == panel["branch"] and case["site"] == panel["site"]
                     and case["mode"] == "diffusive" and case["phase_hour"] == 0 and case["inner_s"] == step]
            compare(sorted(metadata[name]["seed"] for name in names), panel["seeds"], "ensemble-seeds")
            curves.append({metric: np.mean([[v[metric] for v in values[name]] for name in names], axis=0) for metric in panel["fractions"]})
        computed = {metric: contrast(curves[0][metric], curves[1][metric]) for metric in panel["fractions"]}
        compare(computed, panel["fractions"], "three-seed-refinement")
        compare([name for name, val in computed.items() if val["time_mean_absolute"] > .005], panel["failed_fraction_screens"], "ensemble-failures")
    for case in integrity["cases"]:
        name = case["name"]
        compare(raw_hashes["primary", name], raw_hashes["integrity", name], "isolated-build-raw-parity")
        compare(configs["primary", name], configs["integrity", name], "isolated-build-spec-parity")
        compare(case["exact_parsed_rows"], True, "integrity-gate")
    receipt = {"success": True, "checks": checks, "case_count": len(values), "integrity_cases": 6,
               "hourly_ledgers": hours, "manifest_sha256": digest(evidence/"manifest.json"), "source_sha256": digest(__file__),
               "scope": "Public raw-byte/specification reconstruction, mass/clock ledgers, all paired/step/storage/spatial scores and preserved failure screens. No native engine or forcing used."}
    (work/"reproduction.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
