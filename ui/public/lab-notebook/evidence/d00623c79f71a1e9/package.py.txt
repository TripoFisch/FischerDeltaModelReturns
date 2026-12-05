"""Package accepted restart records, retained failures and exact native sources."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import tarfile
import tempfile


PUBLIC_ASSET_LIMIT = 8_000_000
PART_ESTIMATE_LIMIT = 7_500_000


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_parts(out, records):
    """Keep each archive below the web publisher's existing asset limit."""
    groups = [[]]
    estimated = 0
    for member, path in sorted(records.items()):
        # The allowance covers tar headers/padding; final compressed bytes are
        # checked independently, so the estimate cannot waive the publisher cap.
        size = len(gzip.compress(path.read_bytes(), mtime=0)) + 2048
        if groups[-1] and estimated + size > PART_ESTIMATE_LIMIT:
            groups.append([])
            estimated = 0
        groups[-1].append((member, path))
        estimated += size
    archives = []
    for number, entries in enumerate(groups, 1):
        target = out / f"raw-records-{number:02d}.tar.gz"
        with tarfile.open(target, "w:gz") as archive:
            for member, path in entries:
                archive.add(path, arcname=member, recursive=False)
        assert target.stat().st_size <= PUBLIC_ASSET_LIMIT, target
        archives.append({"name": target.name, "sha256": sha(target),
                         "bytes": target.stat().st_size, "files": len(entries)})
    return archives


def repack_public(evidence, out):
    """Repackage existing evidence without rerunning or rewriting any member."""
    original = json.loads((evidence / "raw-manifest.json").read_text())
    with tempfile.TemporaryDirectory(prefix="restart-repack-", dir=out.parent) as scratch:
        scratch = Path(scratch)
        records, seen, archives = {}, set(), []
        for item in original["archives"]:
            path = evidence / item["name"]
            assert sha(path) == item["sha256"], path
            with tarfile.open(path) as archive:
                members = archive.getmembers()
                assert all(member.isfile() for member in members), path
                names = {member.name for member in members}
                assert len(names) == len(members) and not seen.intersection(names)
                seen.update(names)
                archive.extractall(scratch, filter="data")
            if item["name"] == "native-sources.tar.gz":
                assert path.stat().st_size <= PUBLIC_ASSET_LIMIT
                shutil.copyfile(path, out / path.name)
                archives.append(item)
            else:
                records.update({name: scratch / name for name in names})
        assert seen == original["files"].keys()
        for name, expected in original["files"].items():
            assert sha(scratch / name) == expected, name
        archives = write_parts(out, records) + archives
    (out / "raw-manifest.json").write_text(json.dumps({
        "files": original["files"], "archives": archives,
        "publication_asset_limit_bytes": PUBLIC_ASSET_LIMIT,
    }, indent=2) + "\n")
    print(json.dumps({"archives": archives, "raw_files": len(original["files"]),
                      "all_original_member_hashes_preserved": True}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--from-public", action="store_true",
                        help="ROOT is an existing public evidence directory; preserve all member bytes")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    if args.from_public:
        repack_public(root, out)
        return
    records = {}
    accepted = root / "trajectory-restarts-j3"
    for label, directory in (("accepted", accepted), ("failed-permissions", root / "trajectory-restarts-j1"),
                             ("failed-decimal-coordinate", root / "trajectory-restarts-j2")):
        for path in directory.iterdir():
            if path.is_file():
                records[label + "/" + path.name] = path
        for subdir in ("specs", "runs"):
            if (directory / subdir).is_dir():
                for path in (directory / subdir).iterdir():
                    if path.is_file():
                        records[label + "/" + subdir + "/" + path.name] = path
    records["read-only/hourly-path-diagnostic.json"] = root / "shoreline-tests/hourly-path-diagnostic.json"
    records["read-only/trace_hourly.py"] = Path("/tmp/shoreline-trace-hourly-j.py")
    sources = {}
    source_roots = [("accepted/" + name, accepted / name) for name in ("source60", "source30", "source15", "source7p5")]
    source_roots.append(("failed-decimal-coordinate/source60", root / "trajectory-restarts-j2/source60"))
    for prefix, source in source_roots:
        for path in source.rglob("*"):
            if path.is_file():
                sources[prefix + "/" + path.relative_to(source).as_posix()] = path
    files = {}
    archives = write_parts(out, records)
    files.update({name: sha(path) for name, path in records.items()})
    for name, entries in (("native-sources.tar.gz", sources),):
        target = out / name
        with tarfile.open(target, "w:gz") as archive:
            for member, path in sorted(entries.items()):
                archive.add(path, arcname=member, recursive=False)
                files[member] = sha(path)
        assert target.stat().st_size <= PUBLIC_ASSET_LIMIT, target
        archives.append({"name": name, "sha256": sha(target), "bytes": target.stat().st_size,
                         "files": len(entries)})
    (out / "raw-manifest.json").write_text(json.dumps({
        "files": dict(sorted(files.items())), "archives": archives,
        "publication_asset_limit_bytes": PUBLIC_ASSET_LIMIT,
    }, indent=2) + "\n")
    print(json.dumps({"archives": archives, "raw_files": len(files)}))


if __name__ == "__main__":
    main()
