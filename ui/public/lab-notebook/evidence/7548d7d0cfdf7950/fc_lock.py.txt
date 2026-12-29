"""Keep source reconstruction, coefficient and pulse comparisons distinct."""

import sys

from fc_fetch import ARCHIVE, HERE, ROOT, digest, now, read, save

COEFF = [
    "dimensions",
    "coefficients",
    "factors",
    "sensitivity",
    "isovels",
    "renton",
    "section",
]
PULSE = ["arrivals", "refinement", "passages", "distributions", "audit"]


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
    return hashes(files, ROOT)


def inputs():
    record = read("source")["receipts"][ARCHIVE.name]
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
            "support.json",
            "probes.json",
            "variance.json",
            "synthetic.json",
            "cutoff.json",
            "design.md",
            "fc_native.py",
            "fc_waves.py",
            "fc_audit.py",
        )
    )
    assert not any(n + ".json" in names for n in COEFF + PULSE)
    seal("pre", names)


def check():
    require("pre")


def choose():
    check()
    assert not any((HERE / (n + ".json")).exists() for n in PULSE)
    seal("chosen", ["pre.json", *(n + ".json" for n in COEFF)])


def selected():
    check()
    require("chosen")


def scored():
    selected()
    seal("evaluated", ["chosen.json", *(n + ".json" for n in PULSE)])


def complete():
    selected()
    require("evaluated")


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
