"""Execute unchanged retained-capture comparisons and independent scalar audits.

No network or numerical model calls. The input/source freeze is checked before
and after all computations. Outputs require a new directory.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    frozen = json.loads(args.freeze.read_bytes())

    def check():
        for name, digest in frozen["members"].items():
            path = args.root / name
            if not path.is_relative_to(args.root) or path.is_symlink() or sha(path) != digest:
                raise ValueError("frozen package member differs: " + name)
        for name, digest in frozen["forecast_files"].items():
            if sha(args.frozen / name) != digest:
                raise ValueError("frozen forecast or baseline differs: " + name)

    check()
    args.out.mkdir(parents=True, exist_ok=False)
    comparison = load(args.root / "compare.py", "retained_comparison")
    audit = load(args.root / "audit_v2.py", "independent_comparison_audit")
    full = load(args.root / "full_audit_v2.py", "independent_capture_audit")
    result = {"started_at": datetime.now(timezone.utc).isoformat(), "freeze_sha256": sha(args.freeze),
              "run_source_sha256": sha(Path(__file__)), "captures": {}, "comparisons": {}}
    for capture in frozen["new_captures"]:
        answer = full.audit(args.root / "evidence/inputs" / capture, args.frozen)
        (args.out / (capture + "-audit.json")).write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
        result["captures"][capture] = answer
    for plan in frozen["comparison_plans"]:
        path = args.root / plan
        name = path.stem
        comparison.execute(args.root, args.frozen, args.out / name, path)
        answer = audit.audit(args.root, args.frozen, path, args.out / name / "comparison.json")
        (args.out / name / "independent-audit.json").write_text(json.dumps(answer, indent=2) + "\n", encoding="utf-8")
        result["comparisons"][name] = answer
    check()
    result.update(passed=True, finished_at=datetime.now(timezone.utc).isoformat(), checked_package_members=len(frozen["members"]))
    (args.out / "execution.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
