"""Keep these comparisons separate from the earlier development evidence."""

from __future__ import annotations

import sys
from datetime import UTC, datetime

from id_sources import HERE, ROOT, SV, digest, inputs, previous, read, save


def hashes(names, folder=HERE):
    return {k: digest(folder / k) for k in sorted(names)}


def deps():
    paths = previous("pre")["dependencies"]
    assert hashes(paths, ROOT) == paths
    files = [
        "sv_" + f + ".py"
        for f in (
            "sources",
            "measure",
            "fold",
            "models",
            "bench",
            "score",
            "checks",
            "mixing",
            "moon",
            "routes",
        )
    ]
    files += [
        "pre.json",
        "chosen.json",
        "sources.json",
        "scores-2023.json",
        "scores-2024.json",
        "registry.json",
    ]
    return paths | hashes([(SV / f).relative_to(ROOT).as_posix() for f in files], ROOT)


def stamp(name, body):
    assert not (HERE / (name + ".json")).exists()
    save(name, {"utc": datetime.now(UTC).isoformat(), **body})


def lock():
    names = [f.name for f in HERE.iterdir() if f.is_file()]
    assert all(
        n in names
        for n in (
            "design.md",
            "sources.json",
            "identity.json",
            "clocks.json",
            "continuity.json",
            "storage.json",
            "locations.json",
            "weighting.json",
            "conditions.json",
            "synthetic.json",
        )
    )
    assert not any(n.startswith(("comparison-", "sensitivity-")) for n in names)
    stamp("pre", {"files": hashes(names), "dependencies": deps(), "inputs": inputs()})


def check():
    pre = read("pre")
    assert pre["files"] == hashes(pre["files"])
    assert pre["dependencies"] == deps()
    assert pre["inputs"] == inputs()


def scores(stage):
    years = (2021, 2022) if stage == "development" else (2023, 2024)
    names = [
        "support-" + stage + ".json",
        *[f"{k}-{y}.json" for k in ("comparison", "sensitivity") for y in years],
    ]
    first = (
        ["pre.json", "selection.json"] if stage == "development" else ["chosen.json"]
    )
    return hashes(first + names)


def seal():
    check()
    assert not (HERE / "support-later.json").exists()
    stamp("chosen", {"files": scores("development")})


def selected():
    check()
    assert read("chosen")["files"] == scores("development")


def finish():
    selected()
    stamp("evaluated", {"files": scores("later")})


def complete():
    selected()
    assert read("evaluated")["files"] == scores("later")


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, seal, selected, finish, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
