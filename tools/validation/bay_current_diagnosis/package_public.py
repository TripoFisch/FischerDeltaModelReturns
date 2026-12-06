"""Package fixed diagnostic evidence; each download stays below 8MB."""

from pathlib import Path
import argparse, hashlib, json, shutil, tarfile


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("study", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    payload = a.output / "payload"
    payload.mkdir()

    def copy(source, name):
        target = payload / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    def tree(source, name):
        for f in sorted(source.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                copy(f, Path(name) / f.relative_to(source))

    for sub in ["decomposition-r1", "native-compare-r2", "speed-support-r1"]:
        tree(a.study / sub, sub)
    for f in [
        "results.json",
        "coverage.json",
        "completion.json",
        "preparation.json",
        "plan.json",
        "evaluate.py",
        "ownership.npz",
    ]:
        copy(a.study / "radar-500m-r2" / f, Path("radar-500m") / f)
    tree(a.study / "radar-500m-r2/pairs", "radar-500m/pairs")
    tree(a.study / "radar-500m-r2/methods", "methods")
    legacy = Path(
        "/srv/fdmr-compute/research/bay-nearshore-current-20261205o/controls-o1"
    )
    copy(legacy / "results.json", "legacy/results.json")
    tree(legacy / "pairs", "legacy/pairs")
    for f in ["results.json", "declaration.json"]:
        copy(a.study / "acquire-r2" / f, Path("acquisition") / f)
    for f in sorted((a.study / "source").glob("*")):
        if f.is_file() and f.suffix in [".py", ".json", ".md"]:
            copy(f, Path("source") / f.name)
    audit = Path("/srv/fdmr-compute/research/coastal-native-p3-20261206s")
    for f in ["bay-500m-independent-review.json", "audit_bay_500m.py"]:
        copy(audit / f, Path("audit") / f)
    records = [
        {
            "file": p.relative_to(payload).as_posix(),
            "bytes": p.stat().st_size,
            "sha256": sha(p),
        }
        for p in sorted(payload.rglob("*"))
        if p.is_file()
    ]
    groups = []
    group = []
    size = 0
    for row in records:
        if row["bytes"] >= 8_000_000:
            raise ValueError("Payload exceeds notebook limit: " + row["file"])
        if group and size + row["bytes"] > 6_400_000:
            groups.append(group)
            group = []
            size = 0
        group.append(row)
        size += row["bytes"]
    if group:
        groups.append(group)
    archives = []
    for i, group in enumerate(groups):
        path = a.output / f"bay-diagnosis-{i:02}.tar.gz"
        with tarfile.open(path, "w:gz", compresslevel=6) as tar:
            for row in group:
                tar.add(payload / row["file"], arcname=row["file"])
        assert path.stat().st_size < 8_000_000
        archives.append(
            {
                "file": path.name,
                "bytes": path.stat().st_size,
                "sha256": sha(path),
                "payload": [r["file"] for r in group],
            }
        )
    (a.output / "manifest.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "scope": "Bay diagnostic only; no accepted physics change or forecast claim. Raw native source blocks remain hash-bound on compute; selected native layers and all arithmetic pairs are public. Original studies unchanged.",
                "source_sha256": sha(__file__),
                "payload": records,
                "archives": archives,
            },
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            {
                "files": len(records),
                "archives": len(archives),
                "bytes": sum(r["bytes"] for r in archives),
                "manifest_sha256": sha(a.output / "manifest.json"),
            }
        )
    )


if __name__ == "__main__":
    main()
