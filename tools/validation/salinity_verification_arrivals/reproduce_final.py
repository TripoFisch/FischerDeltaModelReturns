"""Read-only replay of all retained independent audits; never retrieves data."""
import argparse
import hashlib
import json
from pathlib import Path

from run_batch import load


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--frozen", type=Path)
    args = parser.parse_args()
    root = args.root
    frozen = args.frozen or root.parent / "salinity_prospective_contest/evidence"
    protocol = json.loads((root / "protocol.json").read_bytes())
    allowed = set(protocol["included_scheduled_hours"])
    full = load(root / "full_audit.py", "retained_full_audit")
    amended = load(root / "full_audit_v2.py", "amended_full_audit")
    audit = load(root / "audit.py", "retained_comparison_audit")
    amended_comparison = load(root / "audit_v2.py", "amended_comparison_audit")
    manifests = sorted((root / "manifests").glob("*.json"))
    manifests += sorted((root / "final-manifests").glob("*.json"))
    if not manifests:
        raise ValueError("no retained batch manifests")
    total, batches = 0, []
    for manifest_path in manifests:
        manifest = json.loads(manifest_path.read_bytes())
        for name, digest in manifest["members"].items():
            path = root / name
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError("retained evidence differs: " + name)
        freeze = json.loads((root / manifest["freeze"]).read_bytes())
        if not set(freeze["new_captures"]) <= allowed:
            raise ValueError("undeclared capture included")
        for name, digest in freeze["members"].items():
            if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
                raise ValueError("execution source/input differs: " + name)
        for name, digest in freeze["forecast_files"].items():
            if hashlib.sha256((frozen / name).read_bytes()).hexdigest() != digest:
                raise ValueError("forecast/baseline changed: " + name)
        result_dir = root / manifest["results"]
        execution = json.loads((result_dir / "execution.json").read_bytes())
        for capture in freeze["new_captures"]:
            selected = amended if manifest_path.parent.name == "final-manifests" else full
            current = selected.audit(root / "evidence/inputs" / capture, frozen)
            saved = execution["captures"][capture]
            if any(current[k] != saved[k] for k in ("passed", "scalar_checks", "accepted_raw_observations", "versions", "audit_sha256")):
                raise ValueError("capture audit differs: " + capture)
            if selected is amended and current["numerical_decision_ties"] != saved["numerical_decision_ties"]:
                raise ValueError("numerical tie diagnostics differ: " + capture)
            total += current["scalar_checks"]
        for plan in freeze["comparison_plans"]:
            name = Path(plan).stem
            selected_comparison = amended_comparison if manifest_path.parent.name == "final-manifests" else audit
            current = selected_comparison.audit(root, frozen, root / plan, result_dir / name / "comparison.json")
            if current != execution["comparisons"][name]:
                raise ValueError("comparison audit differs: " + name)
            total += current["scalar_checks"]
        batches.append(manifest["batch"])
    print(json.dumps({"passed": True, "batches": batches, "independent_scalar_checks": total}))


if __name__ == "__main__":
    main()
