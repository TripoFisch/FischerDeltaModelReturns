"""Freeze launch, kernel, control and comparison support before testing."""

from __future__ import annotations

import sys

from of_fetch import now

from pw_route import RAW
from pw_source import CACHE, HERE, ROOT, SETS, digest, files, read, save


def hashes(names, base=HERE):
    return {k: digest(base / k) for k in sorted(names)}


def dependencies():
    paths = [
        "crates/fdmr-math/src/" + f + ".rs"
        for f in ("dispersion", "lib", "rng", "parcel", "biology", "fate")
    ]
    paths += [
        "crates/fdmr-py/src/lib.rs",
        "crates/fdmr-py/src/biology_bindings.rs",
        "regions/sf-bay-delta/fishing.toml",
    ]
    ref = {
        "bay_feather_outlets_20261229": (
            "of_fetch.py",
            "support-2024.json",
            "support-2026.json",
            "identity.json",
        ),
        "bay_feather_oxygen_20261229": (
            "path.json",
            "imagery.json",
            "geometry.md",
            "support-2024.json",
            "support-2026.json",
        ),
    }
    return hashes(
        paths
        + [f"tools/validation/{k}/{s}" for k, names in ref.items() for s in names],
        ROOT,
    )


def inputs(tags):
    hashes = {}
    for tag in tags:
        for key, (p, _) in files(tag).items():
            if p.parent == CACHE:
                hashes["late/" + p.name] = digest(p)
                hashes["late/" + key + ".receipt"] = digest(p.with_suffix(".receipt"))
            else:
                hashes["old/" + p.name] = digest(p)
    if SETS[0] in tags:
        hashes["map/tile-pool.bin"] = digest(RAW / "tile-pool.bin")
    return hashes


def lock(key, names, tags):
    assert not (HERE / (key + ".json")).exists()
    save(
        key,
        {
            "utc": now(),
            "files": hashes(names),
            "dependencies": dependencies(),
            "inputs": inputs(tags),
        },
    )


def require(key, tags):
    z = read(key)
    assert z["files"] == hashes(z["files"])
    assert z["dependencies"] == dependencies()
    assert z["inputs"] == inputs(tags)


def verify():
    require("pre", [SETS[0]])


def selected():
    verify()
    require("chosen", [])


def transfer():
    selected()
    require("evaluated", SETS[1:])


def products(tag):
    return [
        f"{k}-{tag}.json"
        for k in (
            "audit",
            "scores",
            "stress",
            "quality",
            "exposure",
            "decision",
            "interval",
        )
    ]


def pre():
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert all(
        k in names
        for k in (
            "queries.json",
            "arrival.json",
            "design.md",
            "geometry.json",
            "synthetic.json",
        )
    )
    assert not any((HERE / n).exists() for tag in SETS for n in products(tag))
    assert not list(CACHE.glob("pool-*"))
    lock("pre", names, [SETS[0]])


def choose():
    verify()
    assert not any((HERE / n).exists() for tag in SETS[1:] for n in products(tag))
    assert not list(CACHE.glob("pool-*"))
    lock("chosen", ["pre.json", "manual.json", "bands.json", *products(SETS[0])], [])


def done():
    selected()
    lock(
        "evaluated",
        ["chosen.json", *(n for tag in SETS[1:] for n in products(tag))],
        SETS[1:],
    )


if __name__ == "__main__":
    {fn.__name__: fn for fn in (pre, verify, choose, selected, done, transfer)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
