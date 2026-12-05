"""Package complete bounded-study records and frozen sources below the web cap."""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import subprocess
import tarfile
from pathlib import Path

from run_restarts import sha, write

LIMIT = 8_000_000


def archive_parts(out, label, files):
    groups = [[]]
    size = 0
    for name, path in sorted(files.items()):
        estimate = len(gzip.compress(path.read_bytes(), mtime=0)) + 2048
        if groups[-1] and size + estimate > 7_500_000:
            groups.append([])
            size = 0
        groups[-1].append((name, path))
        size += estimate
    archives = []
    for index, members in enumerate(groups, 1):
        target = out / f"{label}-{index:02d}.tar.gz"
        with tarfile.open(target, "w:gz") as bundle:
            for name, path in members:
                bundle.add(path, arcname=name, recursive=False)
        assert target.stat().st_size < LIMIT, target
        archives.append({"name": target.name, "sha256": sha(target), "bytes": target.stat().st_size, "files": len(members)})
    return archives


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    records, sources = {}, {}
    for name in ("tests-attempt1", "tests-attempt2", "tests-attempt3", "restarts-attempt1", "clouds-attempt1", "clouds-attempt2", "retained-context"):
        directory = root / name
        assert directory.is_dir(), directory
        for path in directory.iterdir():
            if path.is_file():
                records[name + "/" + path.name] = path
            elif path.name in ("specs", "runs", "reference"):
                for item in path.iterdir():
                    if item.is_file():
                        records[name + "/" + path.name + "/" + item.name] = item
            elif path.name.startswith("source"):
                for item in path.rglob("*"):
                    if item.is_file():
                        sources[name + "/" + item.relative_to(directory).as_posix()] = item
    for name in ("source-attempt1.tar.gz", "source-attempt2.tar.gz", "source-attempt3.tar.gz",
                 "run-tests-attempt1.py", "run_tests2.py", "run_tests3.py"):
        records["initial-source-and-runners/" + name] = root / name
    for name in ("run_restarts.py", "run_clouds.py", "native_resource.py", "score.py", "score_clouds.py", "retained_context.py", "package.py"):
        records["executed-study-tools/" + name] = root / name
    for name in ("tests-attempt1", "tests-attempt2", "tests-attempt3"):
        execution = json.loads((root / name / "execution.json").read_text())
        for path, expected in execution["source_manifest"].items():
            assert sha(root / name / "source" / path) == expected
    assert json.loads((root / "tests-attempt3/execution.json").read_text())["success"]
    for name in ("restarts-attempt1", "clouds-attempt2"):
        assert json.loads((root / name / "execution.json").read_text())["success"]
        assert json.loads((root / name / "results.json").read_text())["success"]
    archives = archive_parts(out, "records", records) + archive_parts(out, "native-sources", sources)
    files = {name: sha(path) for name, path in sorted((records | sources).items())}
    write(out / "raw-manifest.json", {"publication_asset_limit_bytes": LIMIT, "archives": archives, "files": files})
    shutil.copyfile(root / "restarts-attempt1/results.json", out / "restart-results.json")
    shutil.copyfile(root / "clouds-attempt2/results.json", out / "cloud-results.json")
    shutil.copyfile(root / "retained-context/results.json", out / "retained-fixed-step-context.json")
    units = ("fdmr-adaptive-tests-k1", "fdmr-adaptive-tests-k2", "fdmr-adaptive-tests-k3", "fdmr-adaptive-restarts-k1",
             "fdmr-adaptive-score-k1", "fdmr-adaptive-clouds-k1", "fdmr-adaptive-clouds-k2",
             "fdmr-adaptive-cloud-score-k1", "fdmr-adaptive-retained-context-k1")
    resources = {}
    for unit in units:
        text = subprocess.check_output(["systemctl", "show", unit + ".service", "-p", "Result", "-p", "CPUUsageNSec",
                                        "-p", "MemoryPeak", "-p", "CPUQuotaPerSecUSec", "-p", "MemoryMax", "-p", "MemorySwapMax"], text=True)
        resources[unit] = dict(line.split("=", 1) for line in text.splitlines() if "=" in line)
    write(out / "resource-receipts.json", resources)
    print(json.dumps({"archives": archives, "files": len(files)}))


if __name__ == "__main__":
    main()
