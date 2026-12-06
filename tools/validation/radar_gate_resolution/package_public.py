"""Archive immutable radar intake evidence, including rejected geometry replies."""

from pathlib import Path
import argparse, hashlib, json, shutil, tarfile


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("intake_root", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    payload = a.output / "payload"
    payload.mkdir()

    def copy(src, dest):
        path = payload / dest
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, path)

    def tree(src, dest):
        for f in sorted(src.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                copy(f, Path(dest) / f.relative_to(src))

    for source, dest in [
        ("radar-500m-p1", "initial"),
        ("radar-500m-p2", "coordinate_probe"),
        ("radar-500m-p2-complete", "corrected"),
    ]:
        tree(a.intake_root / source, dest)
    for name in ["radar-2km-metadata.json", "radar-bounds-summary.json"]:
        copy(a.intake_root / name, Path("summary") / name)
    for f in sorted(Path(__file__).parent.iterdir()):
        if f.is_file() and f.suffix in [".py", ".json", ".md"]:
            copy(f, Path("source") / f.name)
    copy(
        Path(__file__).resolve().parents[3] / "python/fdmr_adapters/hfradar.py",
        "source/production_hfradar.py",
    )
    records = [
        {
            "file": f.relative_to(payload).as_posix(),
            "bytes": f.stat().st_size,
            "sha256": sha(f),
        }
        for f in sorted(payload.rglob("*"))
        if f.is_file()
    ]
    groups = []
    part = []
    size = 0
    for row in records:
        assert row["bytes"] < 8_000_000
        if part and size + row["bytes"] > 6_400_000:
            groups.append(part)
            part = []
            size = 0
        part.append(row)
        size += row["bytes"]
    if part:
        groups.append(part)
    archives = []
    for i, rows in enumerate(groups):
        archive = a.output / f"radar-intake-{i:02}.tar.gz"
        with tarfile.open(archive, "w:gz", compresslevel=6) as t:
            for row in rows:
                t.add(payload / row["file"], arcname=row["file"])
        assert archive.stat().st_size < 8_000_000
        archives.append(
            {
                "file": archive.name,
                "bytes": archive.stat().st_size,
                "sha256": sha(archive),
                "payload": [r["file"] for r in rows],
            }
        )
    manifest = {
        "schema": 1,
        "source_sha256": sha(__file__),
        "normalized_sha256": "278abc139eaffc00eb8d89989d60503b1f40a951c5926fd26a784a3c3d44093c",
        "payload": records,
        "archives": archives,
    }
    (a.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        json.dumps(
            {
                "files": len(records),
                "archives": len(archives),
                "manifest_sha256": sha(a.output / "manifest.json"),
            }
        )
    )


if __name__ == "__main__":
    main()
