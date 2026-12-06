"""Independent complete-cohort budget, fallback, baseline and behavior checks.

No native solver, coupler or producer imports. Coupled differences are numerical
behavior, not measured accuracy. Every raw field remains in the public witnesses.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "gate_coupling_prototype"
GROUPS = {"primary": ("plan.json", "d"), "refinement": ("plan-refinement.json", "e"),
          "fine_grid": ("plan-fine-grid.json", "f"), "fine_cfl": ("plan-fine-cfl.json", "g")}
NAMES = ("reconstructed", "zero_slope", "no_outflow", "dispersion_fallback", "port_fallback",
         "topology_fallback", "junction_buffer_fallback", "dry_fallback", "donor_budget_fallback",
         "invalid_partition_fallback")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expected_cases():
    result = {}
    for group, (filename, _) in GROUPS.items():
        for family in read(PRIOR / filename)["cases"]:
            for layers in family["layers"]:
                for dt in family["dt_s"]:
                    identity = f"{group}/{family['family']}-l{layers}-dt{dt}"
                    result[identity] = False
                    if family["family"] == "density_exchange":
                        result[identity + "-zero-dye"] = True
    return result


def arrays(folder):
    with np.load(folder / "witness.npz", allow_pickle=False) as z:
        data = {k: z[k] for k in z.files}
    require(all(np.isfinite(v).all() for v in data.values()), "nonfinite raw witness")
    require(np.all(np.diff(data["time_s"]) > 0), "duplicate or unordered raw clock")
    return data


def decisions(folder, scheme, data):
    with (folder / "transport-audit.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(data["time_s"]) - 1, "decision audit missing accepted step")
    declaration = read(folder / "declaration.json")
    size = len(declaration["cell_lengths_m"]) * declaration["layers"]
    totals = {scalar: dict.fromkeys(NAMES, 0) for scalar in ("salt", "dye")}
    for i, row in enumerate(rows):
        require(int(row["step"]) == i, "decision step repeated or missing")
        require(float(row["start_s"]) == data["time_s"][i] and float(row["end_s"]) == data["time_s"][i + 1], "decision clock differs")
        require(int(row["substeps"]) == data["substeps"][i] and int(row["iterations"]) == data["iterations"][i], "decision effort differs")
        require(int(row["native_audit_available"]) == int(scheme == "LimitedLinearMinmod"), "audit provenance differs")
        for scalar in totals:
            if scheme == "DonorCell":
                require(all(row[f"{scalar}_{name}"] == "" for name in NAMES), "invented untouched-baseline counts")
                continue
            counts = [int(row[f"{scalar}_{name}"]) for name in NAMES]
            require(min(counts) >= 0 and sum(counts) == size * data["substeps"][i], "nonexclusive or incomplete scalar decisions")
            for name, count in zip(NAMES, counts):
                totals[scalar][name] += count
    result = {"available": scheme != "DonorCell", "scope": "Last accepted native advance only; rejected Picard trials excluded", "counts": totals}
    if scheme != "DonorCell":
        result["fractions"] = {}
        for scalar, counts in totals.items():
            total = sum(counts.values())
            result["fractions"][scalar] = {k: v / total if total else 0. for k, v in counts.items()}
            result["fractions"][scalar]["eligible"] = sum(counts[k] for k in NAMES[:3]) / total if total else 0.
    return result


def field_difference(a, b):
    delta = b - a
    flat = delta.reshape(len(delta), -1)
    return {"rms": float(np.sqrt(np.mean(flat ** 2))), "max_abs": float(np.max(np.abs(flat), initial=0)),
            "mean_signed_by_time": flat.mean(axis=1).tolist(), "max_abs_by_time": np.max(np.abs(flat), axis=1).tolist()}


def comparison(old_folder, new_folder, label):
    old, new = arrays(old_folder), arrays(new_folder)
    common, ia, ib = np.intersect1d(old["time_s"], new["time_s"], return_indices=True)
    require(len(common) > 0, "no common state support")
    report = {"label": label, "common_times_s": common.tolist(),
              "old_only_times_s": np.setdiff1d(old["time_s"], common).tolist(),
              "new_only_times_s": np.setdiff1d(new["time_s"], common).tolist(), "fields": {}}
    for key in ("basin_volume_m3", "basin_salt_psum3", "basin_dye_kg", "gate_volume_m3",
                "gate_salt_psum3", "gate_dye_kg", "gate_face_velocity_ms", "gate_face_flow_m3s"):
        report["fields"][key] = field_difference(old[key][ia], new[key][ib])
    # Only basin boundary states are normalized by the original Picard tolerances.
    declaration = read(old_folder / "declaration.json")
    area = np.asarray(declaration["basin_area_m2"])[None, :, None]
    bed = np.asarray(declaration["basin_bed_m"])[None, :]
    boundary = []
    for data, index in ((old, ia), (new, ib)):
        v = data["basin_volume_m3"][index]
        top = bed + (v / area).sum(axis=2)
        interfaces = top[:, :, None] - np.cumsum(v / area, axis=2)[:, :, :-1]
        salinity = data["basin_salt_psum3"][index] / v
        boundary.append((top, interfaces, salinity))
    report["boundary_differences_in_original_tolerance_units"] = {}
    for j, name in enumerate(("level_m", "interface_m", "salinity_psu")):
        difference = boundary[1][j] - boundary[0][j]
        report["boundary_differences_in_original_tolerance_units"][name] = {
            "max_absolute": float(np.max(np.abs(difference), initial=0)),
            "original_tolerance": declaration["tol"][name],
            "maximum_tolerance_units": float(np.max(np.abs(difference), initial=0)) / declaration["tol"][name]}
    ends, ea, eb = np.intersect1d(old["time_s"][1:], new["time_s"][1:], return_indices=True)
    report["common_interval_end_times_s"] = ends.tolist()
    report["intervals"] = {}
    if len(ends):
        require(np.array_equal(old["time_s"][ea], new["time_s"][eb]), "common interval ends have different starts")
        for key in ("port_amounts", "external_amounts", "coupling_residual", "iterations", "substeps"):
            report["intervals"][key] = field_difference(old[key][ea], new[key][eb])
        report["actual_accepted_boundary_residuals"] = {
            "old_max": old["coupling_residual"].max(axis=0).tolist(),
            "new_max": new["coupling_residual"].max(axis=0).tolist()}
    return report


def baseline_parity(folder, reference, expected):
    records = []
    for source in sorted(reference.glob("*.npz")):
        key = f"matrix-{expected['matrix']}/results/{reference.name}/{source.name}"
        receipt = expected["members"].get(key)
        require(receipt is not None and source.stat().st_size == receipt["bytes"] and sha(source) == receipt["sha256"], "unverified original baseline witness")
        target = folder / source.name
        require(target.is_file(), "missing baseline scientific file")
        with np.load(source, allow_pickle=False) as a, np.load(target, allow_pickle=False) as b:
            require(set(a.files) <= set(b.files), "lost baseline scientific array")
            require(set(b.files) - set(a.files) <= {"guess_retractions"}, "unexpected baseline array support change")
            for name in a.files:
                same = a[name].shape == b[name].shape and a[name].dtype == b[name].dtype and a[name].tobytes() == b[name].tobytes()
                records.append({"file": source.name, "array": name, "bytes": a[name].nbytes, "bitwise_equal": same})
    require(records, "missing original scientific witnesses")
    return {"pass": all(r["bitwise_equal"] for r in records), "arrays": records}


def score(root, prior_research):
    root, prior_research = Path(root), Path(prior_research)
    frozen = read(HERE / "plan-coupled.json")
    require(sha(PRIOR / "audit.py") == frozen["immutable_harness_files_sha256"]["audit.py"], "prior auditor changed")
    spec = importlib.util.spec_from_file_location("independent_prior_budget_audit", PRIOR / "audit.py")
    auditor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(auditor)
    manifest = read(PRIOR / "evidence/manifest.json")
    members = {m["path"]: m for group in manifest["groups"] for m in group["members"]}
    expected = expected_cases()
    result = {"schema": 1, "classification": "Synthetic coupled numerical behavior; no field or physical mixing skill", "plan_sha256": sha(HERE / "plan-coupled.json"),
              "cases": [], "errors": [], "candidate_minus_baseline": [], "zero_dye_diagnostics": [], "baseline_parity": []}
    for scheme in ("DonorCell", "LimitedLinearMinmod"):
        found = {p.parent.relative_to(root / scheme).as_posix() for p in (root / scheme).rglob("witness.npz")}
        if found != set(expected):
            result["errors"].append({"scheme": scheme, "missing": sorted(set(expected) - found), "unexpected": sorted(found - set(expected))})
        for identity in sorted(found & set(expected)):
            folder = root / scheme / identity
            try:
                audit = auditor.audit_case(folder)
                audit.update(identity=identity, scheme=scheme, zero_dye_copy=expected[identity],
                             decisions=decisions(folder, scheme, arrays(folder)))
                result["cases"].append(audit)
                if scheme == "DonorCell" and not expected[identity]:
                    group, name = identity.split("/")
                    matrix = GROUPS[group][1]
                    reference = prior_research / f"gate-coupling-harness-20261206{matrix}/results" / name
                    parity = baseline_parity(folder, reference, {"matrix": matrix, "members": members})
                    parity["identity"] = identity
                    result["baseline_parity"].append(parity)
            except (ValueError, KeyError, OSError, AssertionError) as error:
                result["errors"].append({"scheme": scheme, "identity": identity, "error": str(error)})
    for identity, zero in sorted(expected.items()):
        old, new = root / "DonorCell" / identity, root / "LimitedLinearMinmod" / identity
        try:
            require((old / "declaration.json").read_bytes() == (new / "declaration.json").read_bytes(), "paired declarations changed")
            pair = comparison(old, new, identity)
            result["candidate_minus_baseline"].append(pair)
            if zero:
                original = identity.removesuffix("-zero-dye")
                for scheme in ("DonorCell", "LimitedLinearMinmod"):
                    result["zero_dye_diagnostics"].append(comparison(root / scheme / original, root / scheme / identity, scheme + "/" + identity))
        except (ValueError, KeyError, OSError, AssertionError) as error:
            result["errors"].append({"comparison": identity, "error": str(error)})
    complete = len(result["cases"]) == 94 and all(c["status"] == "pass" and c["case_status"] == "completed" for c in result["cases"])
    parity = len(result["baseline_parity"]) == 42 and all(p["pass"] for p in result["baseline_parity"])
    result["hard_gates_pass"] = complete and parity and not result["errors"]
    result["status"] = "pass" if result["hard_gates_pass"] else "fail"
    result["counts"] = {"cases": len(result["cases"]), "completed": sum(c["case_status"] == "completed" for c in result["cases"]),
                        "budget_checks": sum(c["scalar_checks"] for c in result["cases"]), "paired_cases": len(result["candidate_minus_baseline"]),
                        "zero_dye_pairs": len(result["zero_dye_diagnostics"]), "baseline_arrays": sum(len(p["arrays"]) for p in result["baseline_parity"])}
    result["decision"] = "Keep opt-in. Accounting and numerical differences do not establish observed accuracy. Preserve every failure and the unchanged hydraulic scheduler."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--prior-research", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = score(args.directory, args.prior_research)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({k: result[k] for k in ("status", "hard_gates_pass", "counts")}))
    return 0 if result["hard_gates_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
