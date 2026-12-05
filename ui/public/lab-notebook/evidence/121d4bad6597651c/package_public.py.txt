"""Package complete replay evidence with deduplicated, exactly reconstructible specs."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile

HERE = Path(__file__).resolve().parent
DYNAMIC = ("start", "end", "seed", "network_dispersion", "mesh_diffusivity", "node_diffusivity", "storage",
           "release", "particle_diagnostics", "snapshot_hours", "snapshot_max_tag")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    stage = out/"staging"
    stage.mkdir()
    result = json.loads((root/"all-scores/results.json").read_text())
    integrity = json.loads((root/"integrity-check/results.json").read_text())
    if result.get("primary_168_complete") is not True or result["case_count"] != 176 or integrity.get("success") is not True:
        raise ValueError("All176 primary/component cases and6 integrity repeats are required")
    common = None
    cases = []
    cohorts = [(Path(rec["specs"]), Path(rec["runs"]), "primary") for rec in result["receipts"]]
    cohorts.append((Path("integrity-specs"), Path("integrity-runs"), "integrity"))
    for specdir, rundir, group in cohorts:
        specdir = specdir if specdir.is_absolute() else root/specdir
        rundir = rundir if rundir.is_absolute() else root/rundir
        receipt = json.loads((specdir/"receipt.json").read_text())
        for case in receipt["cases"]:
            specpath = Path(case["file"])
            if sha(specpath) != case["sha256"]:
                raise ValueError("Frozen specification changed before packaging")
            spec = json.loads(specpath.read_text())
            template = {key: None if key in DYNAMIC else value for key, value in spec.items()}
            if common is None:
                common = template
                write(stage/"common-spec-template.json", common)
            if template != common or list(template) != list(common):
                raise ValueError("Specifications require more than the declared common template")
            override = {key: spec[key] for key in DYNAMIC}
            reconstructed = dict(common)
            reconstructed.update(override)
            payload = (json.dumps(reconstructed, separators=(",", ":"), allow_nan=False)+"\n").encode()
            if hashlib.sha256(payload).hexdigest() != case["sha256"]:
                raise ValueError("Public specification reconstruction does not preserve exact original bytes")
            compact = f"{group}/specs/{case['name']}.json"
            raw = f"{group}/runs/{case['name']}.jsonl"
            write(stage/compact, {"original_spec_sha256": case["sha256"], "template_sha256": sha(stage/"common-spec-template.json"), "overrides": override})
            (stage/raw).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(rundir/(case["name"]+".jsonl"), stage/raw)
            log = f"{group}/logs/{case['name']}.log"
            (stage/log).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(rundir/(case["name"]+".log"), stage/log)
            cases.append({"group": group, "case": case, "compact_spec": compact, "raw": raw,
                          "raw_sha256": sha(stage/raw), "log": log})
        for source, name in ((specdir/"receipt.json", specdir.name+".json"), (rundir/"execution.json", rundir.name+".json")):
            target = stage/"receipts"/name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    write(stage/"public-cases.json", cases)
    for name in ("tools", "tools-v2", "baseline-source-v2", "patches"):
        shutil.copytree(root/name, stage/"source"/name, ignore=shutil.ignore_patterns("__pycache__", "target"))
    for name in ("baseline-builds", "baseline-builds-v2", "repair-builds", "shoreline_only-builds", "storage_only-builds"):
        for source in (root/name).iterdir():
            if source.is_file() and source.suffix in (".json", ".log"):
                target = stage/"builds"/name/source.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
    for source in root.glob("*.sh"):
        target = stage/"launch"/source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for name in ("inputs.sha256", "inputs-v2.sha256", "baseline-j1-failure.log", "repair-j4-scoring-failure.log", "forcing-identity-diagnostic.json", "forcing-identity-amendment.json", "public-j7-packaging-failure.log"):
        shutil.copy2(root/name, stage/name)
    shutil.copy2(root/"component-sources-v2/receipt.json", stage/"component-sources.json")
    shutil.copy2(root/"integrity-check/results.json", out/"integrity-check.json")
    shutil.copy2(root/"execution-resources.json", out/"execution-resources.json")
    shutil.copy2(root/"all-scores/results.json", out/"results.json")
    full_curves = json.loads((root/"all-scores/curves.json").read_text())
    compact_curves = {name: {"hours": item["hours"], "values": item["values"]} for name, item in full_curves.items()}
    with gzip.open(out/"curves.json.gz", "wt", encoding="utf-8", compresslevel=9) as target:
        json.dump(compact_curves, target, separators=(",", ":"), allow_nan=False)
        target.write("\n")
    for name in ("plan.json", "integrity-amendment.json", "package_public.py", "reproduce_public.py"):
        shutil.copy2(HERE/name, out/name)
    files = {p.relative_to(stage).as_posix(): {"sha256": sha(p), "bytes": p.stat().st_size}
             for p in sorted(stage.rglob("*")) if p.is_file()}
    chunks, current, size = [], [], 0
    for name, item in files.items():
        if current and size+item["bytes"] > 20*1024*1024:
            chunks.append(current)
            current, size = [], 0
        current.append(name)
        size += item["bytes"]
    if current:
        chunks.append(current)
    archives = []
    for index, names in enumerate(chunks, 1):
        target = out/f"replay-evidence-{index:02d}.tar.gz"
        with tarfile.open(target, "w:gz", compresslevel=9) as archive:
            for name in names:
                archive.add(stage/name, arcname=name, recursive=False)
        if target.stat().st_size > 8_000_000:
            raise ValueError("Public evidence archive exceeds8MB; split without changing payload")
        archives.append({"file": target.name, "sha256": sha(target), "bytes": target.stat().st_size, "files": names})
    for p in out.iterdir():
        if p.is_file() and p.stat().st_size > 8_000_000:
            raise ValueError("Public artifact exceeds8MB")
    manifest = {"complete": True, "primary_cases": 168, "component_cases": 8, "integrity_repeats": 6,
                "files": files, "archives": archives,
                "artifacts": {p.name: {"sha256": sha(p), "bytes": p.stat().st_size} for p in sorted(out.iterdir()) if p.is_file()},
                "curves_scope": "Every case/hour and all fraction/handoff curves. Full2D and per-unit storage arrays remain in complete raw replay archives; they are not duplicated in compact curves.",
                "full_compute_curves_sha256": sha(root/"all-scores/curves.json"),
                "reproduction_limit": "Scores and full specifications reconstruct publicly; forcing and native binaries remain on compute with hashes. Native reruns require those inputs or equivalent retrieval."}
    write(out/"manifest.json", manifest)
    print(json.dumps({"archives": len(archives), "archived_files": len(files), "public_bytes": sum(p.stat().st_size for p in out.iterdir() if p.is_file())}), flush=True)


if __name__ == "__main__":
    main()
