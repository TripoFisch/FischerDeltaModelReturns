"""Read-only, predeclared paired comparison and actual-booking audit of all 48 cases."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S = load("paired_score", "score.py")
A = load("paired_audit", "audit.py")


def comparison_rows(baseline, candidate):
    """Retain every signed group and time change; do not select winning panels."""
    identity = lambda c: (c["carrier"], c["dx_m"], c["target_advection_courant"])
    base = {identity(c): c for c in baseline}
    new = {identity(c): c for c in candidate}
    S.require(len(base) == len(baseline) and len(new) == len(candidate) and base.keys() == new.keys(),
              "paired case identities differ or repeat")
    groups, panels = [], []
    for key in sorted(base):
        b, c = base[key], new[key]
        carrier, dx, courant = key
        n, volume = int(4000 / dx), 10000 * dx
        for profile in S.PROFILES:
            initial = S.exact_mass(np.arange(n) * dx, (np.arange(n) + 1) * dx, profile, 0.)
            tolerance = {"relative_l1": 2 * (n * S.ABS / 50 + S.REL),
                         "concentration_rmse": 2 * (S.ABS / volume + S.REL * float(initial.max()) / volume)}
            for layer in (0, 1):
                field = f"{profile}_layer{layer}"
                row = {"carrier": carrier, "dx_m": dx, "courant": courant, "profile": profile, "layer": layer}
                for label, metric in (("relative_l1", "rms_over_eight_noninitial_common_times"),
                                      ("concentration_rmse", "rms_concentration_error_over_eight_noninitial_times")):
                    old, actual = b["continuum_l1_summary"][field][metric], c["continuum_l1_summary"][field][metric]
                    row[label] = {"baseline": old, "candidate": actual, "candidate_minus_baseline": actual - old,
                                  "relative_reduction": 1 - actual / old if old > 0 else None,
                                  "accounting_envelope": tolerance[label],
                                  "raw_harm": actual > old, "harm_beyond_envelope": actual - old > tolerance[label]}
                row["pass"] = all(not row[label]["harm_beyond_envelope"] for label in tolerance)
                groups.append(row)
        bytime = lambda case: {(r["time_s"], r["profile"], r["layer"]): r for r in case["scores"] if r["time_s"] > 0}
        bt, ct = bytime(b), bytime(c)
        S.require(bt.keys() == ct.keys() and len(bt) == 32, "paired time support differs")
        for time, profile, layer in sorted(bt):
            old, actual = bt[time, profile, layer], ct[time, profile, layer]
            panel = {"carrier": carrier, "dx_m": dx, "courant": courant, "profile": profile,
                     "layer": layer, "time_s": time}
            for metric in ("relative_l1_mass_error", "concentration_rmse_kgm3", "max_concentration_error_kgm3"):
                panel[metric] = {"baseline": old[metric], "candidate": actual[metric],
                                 "candidate_minus_baseline": actual[metric] - old[metric],
                                 "raw_harm": actual[metric] > old[metric]}
            panels.append(panel)
    return groups, panels


def compare(directory, prior_manifest):
    directory, prior_manifest = Path(directory), Path(prior_manifest)
    baseline = S.score_package(directory / "DonorCell")
    candidate = S.score_package(directory / "LimitedLinearMinmod")
    prior = S.read_json(prior_manifest)["files"]
    parity, audits, errors = [], [], []
    for scheme in S.SCHEMES:
        for meta in sorted((directory / scheme).rglob("metadata.json")):
            try:
                audit = A.audit_case(meta.parent)
                audit["case"] = meta.parent.name
                audits.append(audit)
            except (ValueError, KeyError, OSError) as error:
                errors.append({"scheme": scheme, "case": meta.parent.name, "error": str(error)})
            if scheme == "DonorCell":
                for filename in ("steps.csv", "snapshots.csv"):
                    key = f"controls/{meta.parent.name}/{filename}"
                    path = meta.parent / filename
                    actual, expected = S.sha(path) if path.is_file() else None, prior.get(key)
                    parity.append({"file": key, "actual_sha256": actual, "retained_sha256": expected,
                                   "bitwise_equal": actual is not None and actual == expected})
    try:
        groups, panels = comparison_rows(baseline["cases"], candidate["cases"])
    except S.EvidenceError as error:
        errors.append({"scope": "paired support", "error": str(error),
                       "consequence": "No paired decision; individual scored cases and errors retained"})
        groups, panels = [], []
    hard = (baseline["status"] == candidate["status"] == "pass" and not errors
            and len(audits) == 48 and all(a["status"] == "pass" for a in audits)
            and len(parity) == 48 and all(p["bitwise_equal"] for p in parity))
    decision = hard and len(groups) == 96 and len(panels) == 768 and all(r["pass"] for r in groups)
    return {"schema": 1, "status": "pass" if decision else "fail", "hard_gates_pass": hard,
            "fixed_candidate_accuracy_gate_pass": decision,
            "classification": "Synthetic fixed-carrier comparison; not field skill or hydraulic time-order validation",
            "comparison_plan_sha256": S.COMPARISON_PLAN_SHA,
            "source_sha256": {p: S.sha(Path(__file__).with_name(p)) for p in ("compare.py", "score.py", "audit.py")},
            "prior_manifest_sha256": S.sha(prior_manifest), "errors": errors,
            "baseline": baseline, "candidate": candidate,
            "baseline_byte_parity": parity, "booking_audits": audits,
            "group_comparisons": groups, "all_noninitial_time_comparisons": panels,
            "counts": {"groups": len(groups), "panels": len(panels),
                       "group_harms_beyond_envelope": sum(not r["pass"] for r in groups),
                       "group_raw_l1_harms": sum(r["relative_l1"]["raw_harm"] for r in groups),
                       "group_raw_concentration_harms": sum(r["concentration_rmse"]["raw_harm"] for r in groups),
                       "time_raw_l1_harms": sum(r["relative_l1_mass_error"]["raw_harm"] for r in panels),
                       "time_raw_concentration_harms": sum(r["concentration_rmse_kgm3"]["raw_harm"] for r in panels)},
            "limitations": ["Actual full-grid booking reconstruction covers only the frozen witness schedule; every step also has inventories and decision summaries.",
                            "Global inventory and bound summaries at other steps remain producer-reported.",
                            "No tuning, fitted gains, field comparison, production default change or hydraulic-method change."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--prior-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="Explicit new receipt; refuses overwrite. Default stdout only.")
    args = parser.parse_args()
    result = compare(args.directory, args.prior_manifest)
    body = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(body)
        print(json.dumps({k: result[k] for k in ("status", "hard_gates_pass", "counts")}))
    else:
        print(body, end="")
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
