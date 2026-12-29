"""Freeze the laboratory-to-field transfer and direct dependencies in advance."""

import sys
from datetime import UTC, datetime

from lt_sources import HERE, OLD, ROOT, digest, read, save, source


def hashes(files, place=HERE):
    return {name: digest(place / name) for name in sorted(files)}


def inputs():
    files = [
        ROOT / "python/fdmr_plugins/river_routing" / name
        for name in ("channel.py", "model.py")
    ]
    files.extend(
        OLD / name
        for name in (
            "source-wark.json",
            "transfer.json",
            "flume_newcastle.py",
            "flume_guarded_fit.py",
            "flume_measurements.py",
            "flume_archives.py",
            "flume_physics.py",
            "flume_geometry.py",
            "flume_sources.py",
            "flume_scores.py",
        )
    )
    return hashes([f.relative_to(ROOT).as_posix() for f in files], ROOT)


def lock():
    source()
    assert not (HERE / "pre.json").exists()
    names = [f.name for f in HERE.iterdir() if f.is_file()]
    assert all("field-" not in n or n == "field-plan.md" for n in names)
    assert all(
        n in names
        for n in (
            "calibrations.json",
            "sources.json",
            "invariants.json",
            "design.md",
            "flow-development-standard.json",
            "area-development.json",
            "checks-development.json",
        )
    )
    first = hashes(names)
    save(
        "pre",
        {
            "utc": datetime.now(UTC).isoformat(),
            "files": first,
            "dependencies": inputs(),
        },
    )


def check():
    source()
    record = read("pre")
    assert record["files"] == hashes(record["files"])
    assert record["dependencies"] == inputs()


if __name__ == "__main__":
    {"lock": lock, "check": check}[sys.argv[1]]()
    print(sys.argv[1], "checked")
