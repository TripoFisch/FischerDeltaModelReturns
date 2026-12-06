"""Append one predeclared scheduled vintage in a NEW staging directory.

The existing package and all previous capture/result bytes are read-only.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import tarfile

HERE = Path(__file__).resolve().parent
PROTOCOL_SHA = "55ad24e040410ad3d9c9dd0692b1612ad3f13db313c50aa0970f593d9f42dfca"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hour", choices=["09", "10", "11"], required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    assert sha(args.package / "protocol.json") == PROTOCOL_SHA
    protocol = json.loads((args.package / "protocol.json").read_bytes())
    capture = "20261206T" + args.hour
    assert capture in protocol["included_scheduled_hours"]
    inventory = json.loads((args.snapshot / "inventory.json").read_bytes())
    record = next(c for c in inventory["captures"] if c["capture"] == capture)
    if record["status"] != "complete":
        raise ValueError("Scheduled capture unavailable; preserve snapshot and report without a fabricated comparison")
    assert not (args.package / "evidence/inputs" / capture).exists()
    for manifest in sorted((args.package / "manifests").glob("*.json")):
        for name, digest in json.loads(manifest.read_bytes())["members"].items():
            assert sha(args.package / name) == digest, "earlier package evidence changed: " + name
    for name, item in inventory["files"].items():
        assert sha(args.snapshot / "retained" / name) == item["sha256"]
        assert (args.snapshot / "retained" / name).stat().st_size == item["bytes"]
        if not name.startswith("inputs/" + capture + "/"):
            assert sha(args.package / "evidence" / name) == item["sha256"], "installed contract changed"
    prior = sorted(p.name for p in (args.package / "evidence/inputs").iterdir()
                   if p.is_dir() and p.name < capture and (p / "complete.json").is_file())
    assert prior and protocol["fixed_anchor"] in prior
    older = sorted({protocol["fixed_anchor"], prior[-1]})
    args.out.mkdir(parents=True, exist_ok=False)
    root = args.out / "stage/tools/validation/salinity_verification_arrivals"
    shutil.copytree(args.package, root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copytree(args.snapshot / "retained/inputs" / capture, root / "evidence/inputs" / capture)
    for name in ("inventory.json", "snapshot-receipt.json"):
        shutil.copyfile(args.snapshot / name, root / "evidence" / ("t" + args.hour + "-" + name))
    legacy = root.parent / "salinity_live_verification/evidence/executed-source-v1/verify.py"
    legacy.parent.mkdir(parents=True)
    shutil.copyfile(args.package.parent / "salinity_live_verification/evidence/executed-source-v1/verify.py", legacy)
    base_plan = json.loads((args.package / "plans/plan-t05-t06.json").read_bytes())
    plans = []
    for previous in older:
        plan = dict(base_plan, older_capture=previous, newer_capture=capture)
        for role in ("older", "newer"):
            plan[role + "_complete_sha256"] = sha(root / "evidence/inputs" / plan[role + "_capture"] / "complete.json")
        name = f"plans/plan-t{previous[-2:]}-t{args.hour}.json"
        save(root / name, plan)
        plans.append(name)
    files = {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*")) if p.is_file()}
    freeze = {"schema": 1, "frozen_at": datetime.now(timezone.utc).isoformat(), "protocol_sha256": PROTOCOL_SHA,
              "new_captures": [capture], "comparison_plans": plans, "members": files,
              "forecast_files": {"prospective-results-s5/retrospective.npz": protocol["prediction_sha256"],
                                 "baseline-primary-s6/baselines.npz": protocol["baseline_sha256"]},
              "independent_legacy_normalizer_sha256": sha(legacy), "input_asof": inventory["snapshot_at"]}
    freeze_name = "freezes/batch-t" + args.hour + ".json"
    save(root / freeze_name, freeze)
    archive_path = args.out / "source.tar.gz"
    with tarfile.open(archive_path, "w:gz") as archive:
        for path in sorted((args.out / "stage").rglob("*")):
            if path.is_file():
                archive.add(path, arcname=path.relative_to(args.out / "stage").as_posix())
    assert archive_path.stat().st_size < 8_000_000
    meta = {"batch": "t" + args.hour, "archive_sha256": sha(archive_path), "archive_bytes": archive_path.stat().st_size,
            "freeze": freeze_name, "freeze_sha256": sha(root / freeze_name), "members": len(files),
            "frozen_at": freeze["frozen_at"], "new_capture": capture, "comparisons": plans}
    save(args.out / "batch-meta.json", meta)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
