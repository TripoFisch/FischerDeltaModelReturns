"""Keep the two dates separate and all transport cases frozen."""

import sys

from fc_fetch import now

from gd_source import ARCHIVE, HERE, ROOT, digest, read, save

FIRST = [
    "velocities",
    "aug-paths",
    "aug-inputs",
    "aug-probing",
    "aug-summary",
    "aug-curves",
]
SECOND = ["sep-paths", "sep-probing", "sep-summary", "sep-curves"]


def hashes(names, base=HERE):
    return {k: digest(base / k) for k in sorted(names)}


def dependencies():
    files = [
        "crates/fdmr-math/src/" + name + ".rs"
        for name in ("lib", "rng", "dispersion", "parcel")
    ]
    files.append("crates/fdmr-py/src/lib.rs")
    for pattern in (
        "v190_dev_46experiment_elucidation_20261210/run_c120_missouri*.py",
        "v190_dev_batch2_elucidation_20261211/run_c131_missouri*.py",
        "v190_dev_batch2_elucidation_20261211/run_c139_missouri*.py",
    ):
        paths = list((ROOT / "tools/validation").glob(pattern))
        assert len(paths) == 1
        files.append(paths[0].relative_to(ROOT).as_posix())
    files.extend(
        "tools/validation/bay_fischer_lab_20261229/" + name
        for name in (
            "fc_model.py",
            "fc_trace.py",
            "fc_data.py",
            "fc_fetch.py",
            "source.json",
            "field.md",
            "section.json",
        )
    )
    return hashes(files, ROOT)


def inputs():
    record = read("geometry")["source"]["receipts"][ARCHIVE.name]
    actual = digest(ARCHIVE)
    assert record["sha256"] == actual and record["bytes"] == ARCHIVE.stat().st_size
    return {ARCHIVE.name: actual}


def seal(name, files):
    assert not (HERE / (name + ".json")).exists()
    save(
        name,
        {
            "utc": now(),
            "files": hashes(files),
            "dependencies": dependencies(),
            "inputs": inputs(),
        },
    )


def require(name):
    doc = read(name)
    assert doc["files"] == hashes(doc["files"])
    assert doc["inputs"] == inputs() and doc["dependencies"] == dependencies()


def lock():
    names = {p.name for p in HERE.iterdir() if p.is_file()}
    assert all(
        n in names
        for n in (
            "geometry.json",
            "synthetic.json",
            "design.md",
            "gd_source.py",
            "gd_flow.py",
            "gd_transport.py",
            "gd_score.py",
        )
    )
    assert not any(n + ".json" in names for n in FIRST + SECOND)
    seal("pre", names)


def check():
    require("pre")


def choose():
    check()
    assert not any((HERE / (n + ".json")).exists() for n in SECOND)
    seal("chosen", ["pre.json", *(n + ".json" for n in FIRST)])


def selected():
    check()
    require("chosen")


def scored():
    selected()
    seal("evaluated", ["chosen.json", *(n + ".json" for n in SECOND)])


def complete():
    selected()
    require("evaluated")


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
