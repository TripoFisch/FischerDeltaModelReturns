"""Audit complete cohorts, retain every sensitivity and matched dye difference."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np

FRACTIONS = ("current_outside_gate", "coast_current", "delta_current", "san_pablo_current", "san_pablo_ever",
             "suisun_carquinez_current", "suisun_carquinez_ever", "ever_exited", "ever_returned", "stored_fraction")
LEDGER = ("in_water", "canal_in_water", "canal_exported", "network_to_sea", "mesh_to_sea", "exported", "diverted",
          "lost_at_join", "unsupported_at_join")
CUMULATIVE = ("ever_exited", "ever_returned", "exit_crossings", "return_crossings", "ever_san_pablo", "ever_suisun_carquinez")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def stripped(rows):
    result = copy.deepcopy(rows)
    for row in result:
        for mesh in row["meshes"]:
            mesh.pop("diagnostics", None)
    return result


def same_forcing(reference, current):
    """A shared filename alone does not establish shared forcing bytes."""
    if not reference or current != reference:
        raise ValueError("Compared cohorts do not use identical complete forcing mappings")


def mesh_forcing_bijection(spec, declared, current, reference_hash):
    """Bind copied manifests to actual spec files by exact mesh/day and bytes."""
    actual = {}
    for mesh in spec["meshes"]:
        for path in mesh["days"]:
            key = (mesh["id"], Path(path).name)
            if key in actual:
                raise ValueError("Duplicate mesh/day in runtime specification")
            actual[key] = path
    expected = {}
    for field in declared:
        key = (field["mesh"], Path(field["path"]).name)
        if key in expected:
            raise ValueError("Duplicate mesh/day in prior frozen manifest")
        expected[key] = field
    if expected.keys() != actual.keys():
        raise ValueError("Missing or extra mesh/day in prior/runtime forcing support")
    proof = []
    for key, field in expected.items():
        path = actual[key]
        if current.get(path) != field["sha256"] or reference_hash(field["path"]) != field["sha256"]:
            raise ValueError("Prior copied forcing and runtime forcing bytes differ")
        proof.append({"mesh": key[0], "day": key[1], "reference_path": field["path"], "runtime_path": path,
                      "reference_actual_sha256": field["sha256"], "runtime_actual_sha256": current[path],
                      "paths_differ": field["path"] != path})
    return proof


def checked(rows, spec):
    duration = int((spec["end"]-spec["start"])/3600)
    if [r["hours"] for r in rows] != list(range(1, duration+1)):
        raise ValueError("Missing, duplicate or truncated hourly support")
    values = []
    previous = None
    for r in rows:
        if r["t"] != spec["start"]+r["hours"]*3600 or r["released"] != 4096:
            raise ValueError("Release or absolute clock changed")
        if not all(np.isfinite(r[k]) and r[k] >= 0 for k in LEDGER):
            raise ValueError("Invalid mass ledger")
        if abs(sum(r[k] for k in LEDGER)-4096) > 1e-6 or abs(r["accounted"]-4096) > 1e-6:
            raise ValueError("Mass accounting fails")
        if r["lost_at_join"] or r["unsupported_at_join"]:
            raise ValueError("Lost or unsupported join mass")
        reach_mass = sum(m["in_water"] for m in r["meshes"])+sum(n["in_water"] for n in r["networks"])
        if abs(reach_mass-r["in_water"]-r["canal_in_water"]) > 1e-6:
            raise ValueError("Per-reach inventory differs from Region water inventory")
        g = r["golden_gate"]
        if g["sample_s"] != 300 or not 0 <= g["ever_returned"] <= g["ever_exited"] <= 4096:
            raise ValueError("Invalid fate sampling or order")
        if previous is not None and any(g[k] < previous[k] for k in CUMULATIVE):
            raise ValueError("Cumulative fate decreases")
        previous = g
        stored = 0.0
        mesh_tags = set()
        for mesh in r["meshes"]:
            if not 0 <= mesh["inside_mouth"] <= mesh["in_water"] <= 4096:
                raise ValueError("Invalid mesh inventory")
            d = mesh["diagnostics"]
            if d["wet_count"] != mesh["in_water"]:
                raise ValueError("Equal-unit wet parcel count differs from inventory")
            for key in ("center_xy", "covariance_xy", "y_quantiles", "stored_mass", "stored_water"):
                if not all(np.isfinite(d[key])):
                    raise ValueError("Nonfinite spatial or storage diagnostic")
            if (d["wet_count"] == 0) != (d["center_xy"] == []):
                raise ValueError("Spatial support missing")
            if d["wet_count"] and (len(d["center_xy"]) != 2 or len(d["covariance_xy"]) != 3):
                raise ValueError("Incomplete2D diagnostic")
            if any(x < 0 for x in d["stored_mass"]+d["stored_water"]):
                raise ValueError("Negative storage")
            if sum(d["stored_mass"]) > mesh["in_water"]+1e-6:
                raise ValueError("Stored mass exceeds water mass")
            if len(d["stored_mass"]) != len(d["stored_water"]):
                raise ValueError("Storage support changed")
            tags = [point[0] for point in d["tagged_xy"]]
            if len(tags) != len(set(tags)) or any(not 1 <= tag <= 128 for tag in tags):
                raise ValueError("Invalid or duplicate diagnostic tag")
            if mesh_tags.intersection(tags):
                raise ValueError("Duplicate diagnostic tag across meshes")
            mesh_tags.update(tags)
            if any(len(point) != 3 or not all(np.isfinite(point)) for point in d["tagged_xy"]):
                raise ValueError("Invalid2D snapshot")
            if d["snapshot"] != (r["hours"] in spec["snapshot_hours"]):
                raise ValueError("Snapshot clock changed")
            stored += sum(d["stored_mass"])
        bay, coast = r["meshes"]
        item = {"current_outside_gate": (bay["in_water"]-bay["inside_mouth"]+coast["in_water"])/4096,
                "coast_current": coast["in_water"]/4096, "delta_current": r["networks"][0]["in_water"]/4096,
                "stored_fraction": stored/4096, "outer_model_loss": r["mesh_to_sea"]/4096}
        for place in ("san_pablo", "suisun_carquinez"):
            item[place+"_current"] = g["now_"+place]/4096
            item[place+"_ever"] = g["ever_"+place]/4096
        item.update({key: g[key]/4096 for key in ("ever_exited", "ever_returned")})
        if any(not 0 <= item[key] <= 1 for key in FRACTIONS):
            raise ValueError("Invalid fraction")
        item.update(bay_handed_mass=bay["handed_on"], coast_handed_mass=coast["handed_on"],
                    network_handed_mass=r["networks"][0]["handed_on"])
        values.append(item)
    return values


def difference(left, right):
    delta = np.asarray(left)-np.asarray(right)
    return {"time_mean_absolute": float(np.mean(abs(delta))), "maximum_absolute": float(np.max(abs(delta))),
            "mean_signed": float(np.mean(delta)), "panels_signed": {str(h): float(delta[h-1]) for h in (72, 168, len(delta))}}


def paired_points(a, b):
    aa = {p[0]: np.array(p[1:]) for p in a}
    bb = {p[0]: np.array(p[1:]) for p in b}
    common = sorted(aa.keys() & bb.keys())
    distance = [float(np.linalg.norm(aa[k]-bb[k])) for k in common]
    return {"paired_tags": len(common), "left_only": len(aa.keys()-bb.keys()), "right_only": len(bb.keys()-aa.keys()),
            "mean_m": float(np.mean(distance)) if distance else None,
            "rms_m": float(np.sqrt(np.mean(np.square(distance)))) if distance else None,
            "max_m": max(distance) if distance else None}


def spatial(a, b):
    result = {}
    for mesh, index in (("bay", 0), ("coast", 1)):
        center, xq, yq, cov, snapshots = [], [], [], [], []
        for left, right in zip(a, b, strict=True):
            lm, rm = left["meshes"][index], right["meshes"][index]
            ld, rd = lm["diagnostics"], rm["diagnostics"]
            if ld["wet_count"] and rd["wet_count"]:
                center.append(float(np.linalg.norm(np.asarray(ld["center_xy"])-rd["center_xy"])))
                xq.append(float(np.mean(abs(np.asarray(lm["x_quantiles"])-rm["x_quantiles"]))))
                yq.append(float(np.mean(abs(np.asarray(ld["y_quantiles"])-rd["y_quantiles"]))))
                dc = np.asarray(ld["covariance_xy"])-rd["covariance_xy"]
                cov.append(float(np.sqrt(dc[0]**2+2*dc[1]**2+dc[2]**2)))
            if ld["snapshot"]:
                snapshots.append({"hour": left["hours"], **paired_points(ld["tagged_xy"], rd["tagged_xy"])})
        result[mesh] = {"common_wet_hours": len(center), "total_hours": len(a),
                        "centroid_distance_mean_m": float(np.mean(center)) if center else None,
                        "centroid_distance_max_m": max(center) if center else None,
                        "x_quantile_distance_mean_m": float(np.mean(xq)) if xq else None,
                        "y_quantile_distance_mean_m": float(np.mean(yq)) if yq else None,
                        "covariance_frobenius_mean_m2": float(np.mean(cov)) if cov else None,
                        "tagged_snapshots": snapshots}
    return result


def key(c):
    return tuple(c[k] for k in ("branch", "site", "phase_hour", "mode", "seed", "inner_s", "storage"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", type=Path, nargs=2, action="append", required=True, metavar=("SPECS", "RUNS"))
    parser.add_argument("--prior", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    allcases, raw, curves, parity, receipts = [], {}, {}, [], []
    seen = set()
    plan_sha = sha(Path(__file__).with_name("plan.json"))
    prior_receipt_path = args.prior/"eval-i2-specs/receipt.json"
    prior_receipt = json.loads(prior_receipt_path.read_text())
    prior_cases = {c["name"]: c for c in prior_receipt["cases"]}
    checked_builds = {}
    common_fields = None
    reference_hashes = {}
    aliases = None
    def reference_hash(path):
        if path not in reference_hashes:
            reference_hashes[path] = sha(path)
        return reference_hashes[path]
    # Import only frozen cohort enumeration, never a producer's score arithmetic.
    from run import cases as declared_cases
    for specs, runs in args.cohort:
        receipt = json.loads((specs/"receipt.json").read_text())
        execution = json.loads((runs/"execution.json").read_text())
        if execution.get("success") is not True or execution["spec_receipt_sha256"] != sha(specs/"receipt.json"):
            raise ValueError("Complete executed cohort required")
        expected = declared_cases(receipt["cohort"])
        actual = [(c["site"], c["phase_hour"], c["mode"], c["seed"], c["inner_s"], c["storage"]) for c in receipt["cases"]]
        if actual != expected or receipt["plan_sha256"] != plan_sha or execution["plan_sha256"] != plan_sha:
            raise ValueError("Complete frozen cohort identity required")
        if receipt["prior_receipt_sha256"] != sha(prior_receipt_path):
            raise ValueError("Frozen prior source receipt changed")
        if common_fields is None:
            common_fields = receipt["fields"]
            if any(sha(field) != expected for field, expected in common_fields.items()):
                raise ValueError("Frozen forcing bytes changed after execution")
        else:
            same_forcing(common_fields, receipt["fields"])
        executed = {x["name"]: x for x in execution["cases"]}
        if len(executed) != len(actual):
            raise ValueError("Incomplete execution")
        for case in receipt["cases"]:
            if key(case) in seen:
                raise ValueError("Repeated case cannot inflate evidence")
            seen.add(key(case))
            path = runs/(case["name"]+".jsonl")
            record = executed[case["name"]]
            if (record["exit_code"] != 0 or record["output_sha256"] != sha(path)
                    or sha(case["file"]) != case["sha256"] or sha(case["binary"]) != case["binary_sha256"]
                    or record["spec_sha256"] != case["sha256"] or record["binary_sha256"] != case["binary_sha256"]):
                raise ValueError("Exact case output/specification/binary identity required")
            spec = json.loads(Path(case["file"]).read_text())
            expected_name = f"{case['site']}-{case['phase_hour']:02d}-{case['mode']}-{case['seed']}-control"
            if case["prior_name"] != expected_name or spec["seed"] != case["seed"] or spec["storage"] != case["storage"]:
                raise ValueError("Case metadata differs from source or runtime specification")
            prior_case = prior_cases[expected_name]
            proof = mesh_forcing_bijection(spec, prior_case["field_identity"], common_fields, reference_hash)
            if aliases is None:
                aliases = proof
            elif proof != aliases:
                raise ValueError("Prior mesh/day identity mapping differs between compared cases")
            if case["prior_spec_sha256"] != prior_case["sha256"] or sha(prior_case["file"]) != prior_case["sha256"]:
                raise ValueError("Original release specification identity differs")
            expected_spec = json.loads(Path(prior_case["file"]).read_text())
            expected_spec.update(storage=case["storage"], particle_diagnostics=True, snapshot_hours=[h for h in (24,48,72,168,240,318,336)
                                                                                                    if h <= 336-case["phase_hour"]], snapshot_max_tag=128)
            if spec != expected_spec or case["duration_h"] != 336-case["phase_hour"]:
                raise ValueError("Replay differs beyond the declared intervention and diagnostics")
            if case["binary"] not in checked_builds:
                builddir = Path(case["binary"]).parent.parent
                buildpath = builddir/"builds.json"
                if sha(buildpath) != receipt["build_receipt_sha256"]:
                    raise ValueError("Build receipt changed")
                build_receipt = json.loads(buildpath.read_text())
                if build_receipt.get("success") is not True or build_receipt["branch"] != case["branch"]:
                    raise ValueError("Incomplete or wrong-branch build")
                build = next(b for b in build_receipt["builds"] if b["inner_s"] == case["inner_s"])
                sourcepath = builddir/f"source{case['inner_s']}-manifest.json"
                if build["sha256"] != case["binary_sha256"] or sha(sourcepath) != build["source_manifest_sha256"]:
                    raise ValueError("Compiled source/binary binding differs")
                actual_identity = None
                if "identity" in build:
                    actual_identity = json.loads(subprocess.check_output([case["binary"], "--identity"], timeout=10))
                    expected_identity = {"internal_max_dt_s": case["inner_s"], "source_manifest_sha256": sha(sourcepath), "diagnostic_schema": 2}
                    if actual_identity != build["identity"] or actual_identity != expected_identity:
                        raise ValueError("Actual native executable identity differs")
                checked_builds[case["binary"]] = {"binary_sha256": build["sha256"], "build_receipt_sha256": sha(buildpath),
                                                 "source_manifest_sha256": sha(sourcepath), "runtime_identity": actual_identity}
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            values = checked(rows, spec)
            raw[key(case)] = rows
            curves[case["name"]] = {"hours": [r["hours"] for r in rows], "values": values,
                                     "spatial": [{"meshes": [{"x_quantiles": m["x_quantiles"], "diagnostics":
                                          {k: v for k, v in m["diagnostics"].items() if k != "tagged_xy"}}
                                          for m in r["meshes"]]} for r in rows]}
            item = {k: case[k] for k in ("name", "branch", "site", "phase_hour", "mode", "seed", "inner_s", "storage", "duration_h")}
            item.update(output_sha256=sha(path), spec_sha256=sha(case["file"]), binary_sha256=case["binary_sha256"],
                        panels={str(h): values[h-1] for h in (72, 168, len(rows))},
                        max_stored_fraction=max(v["stored_fraction"] for v in values))
            allcases.append(item)
            if case["branch"] == "baseline" and case["inner_s"] == 60 and case["storage"]:
                oldpath = args.prior/"eval-i2-runs"/(case["prior_name"]+".jsonl")
                old = [json.loads(line) for line in oldpath.read_text().splitlines()]
                same = stripped(rows) == old
                parity.append({"name": case["name"], "exact_legacy_metrics": same,
                               "legacy_sha256": sha(oldpath), "new_sha256": sha(path)})
                if not same:
                    raise ValueError("Diagnostic-only baseline failed legacy metric parity")
        receipts.append({"specs": str(specs), "runs": str(runs), "spec_sha256": sha(specs/"receipt.json"),
                         "execution_sha256": sha(runs/"execution.json"), "cases": len(actual),
                         "fields": receipt["fields"], "executed_runner_source_sha256": execution["source_sha256"],
                         "preparer_source_sha256": receipt["source_sha256"], "build_receipt_sha256": receipt["build_receipt_sha256"]})
    lookup = {key(c): c for c in allcases}
    def contrast(left, right, title):
        lc, rc = lookup[left], lookup[right]
        lv, rv = curves[lc["name"]]["values"], curves[rc["name"]]["values"]
        return {"comparison": title, "left": lc["name"], "right": rc["name"],
                "fractions": {k: difference([v[k] for v in lv], [v[k] for v in rv]) for k in FRACTIONS},
                "spatial": spatial(raw[left], raw[right])}
    sensitivity, paired, storage = [], [], []
    for k, case in lookup.items():
        branch, site, phase, mode, seed, inner, held = k
        finer = {60: 30, 30: 15}.get(inner)
        if finer and (branch, site, phase, mode, seed, finer, held) in lookup:
            result = contrast(k, (branch, site, phase, mode, seed, finer, held), f"inner{inner}_minus{finer}")
            result["failed_fraction_screens"] = [name for name, value in result["fractions"].items()
                                                  if value["time_mean_absolute"] > .005]
            sensitivity.append(result)
        baseline = ("baseline", site, phase, mode, seed, inner, held)
        if branch != "baseline" and baseline in lookup:
            paired.append(contrast(k, baseline, branch+"_minus_baseline"))
        unheld = (branch, site, phase, mode, seed, inner, False)
        if held and unheld in lookup:
            storage.append(contrast(k, unheld, "storage_on_minus_off"))
    ensemble = []
    for branch in sorted({c["branch"] for c in allcases}):
        for site in ("chipps", "delta", "richmond_deep", "gate_inside"):
            for coarse, fine in ((60, 30), (30, 15)):
                ks = [(branch, site, 0, "diffusive", seed, step, True) for step in (coarse, fine) for seed in (2027, 2028, 2029)]
                if not all(k in lookup for k in ks):
                    continue
                vv = {step: {metric: np.mean([[v[metric] for v in curves[lookup[(branch, site, 0, "diffusive", seed, step, True)]["name"]]["values"]]
                                                   for seed in (2027, 2028, 2029)], axis=0)
                             for metric in FRACTIONS} for step in (coarse, fine)}
                fractions = {metric: difference(vv[coarse][metric], vv[fine][metric]) for metric in FRACTIONS}
                ensemble.append({"branch": branch, "site": site, "steps_s": [coarse, fine], "seeds": [2027, 2028, 2029],
                                 "fractions": fractions, "failed_fraction_screens": [m for m, v in fractions.items() if v["time_mean_absolute"] > .005]})
    result = {"complete_selected_cohorts": True, "primary_168_complete": sum(c["branch"] in ("baseline", "repair") for c in allcases) == 168,
              "cases": allcases, "case_count": len(allcases), "hourly_ledgers": sum(len(v) for v in raw.values()),
              "mass_handoff_gates_pass": True, "legacy_parity": parity, "source_sha256": sha(__file__), "plan_sha256": plan_sha,
              "native_builds": checked_builds,
              "prior_mesh_field_bijection": aliases,
              "receipts": receipts, "timestep_comparisons": sensitivity, "paired_repair_comparisons": paired,
              "storage_on_off_comparisons": storage, "three_seed_mean_timestep_comparisons": ensemble,
              "interpretation": "Physical repair and numerical sensitivity, not observed accuracy. Preserve all failures; faster flushing is not improvement."}
    write(args.out/"results.json", result)
    (args.out/"curves.json").write_text(json.dumps(curves, separators=(",", ":"), allow_nan=False)+"\n")
    print(json.dumps({k: result[k] for k in ("case_count", "hourly_ledgers", "mass_handoff_gates_pass", "primary_168_complete")}), flush=True)


if __name__ == "__main__":
    main()
