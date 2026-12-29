"""Require immutable prior studies and separate the 2020 path fit from transfer."""

from __future__ import annotations

import sys

from im_sources import ROOT, digest
from im_sources import read as original

from ax_sources import HERE, ID, IM, inputs, now, read, save


def hashes(names, folder=HERE):
    return {key: digest(folder / key) for key in sorted(names)}


def dependencies():
    old = original("pre")["dependencies"]
    assert hashes(old, ROOT) == old
    additional = [(ID / "id_sections.py").relative_to(ROOT).as_posix()]
    for name in (
        "im_sources.py",
        "im_masks.py",
        "im_geometry.py",
        "im_dates.py",
        "im_lock.py",
        "pre.json",
        "flight.json",
        "chosen.json",
        "evaluated.json",
        "registry.json",
        "anchors.json",
        "imagery.json",
        "offsets.json",
        "handoffs.json",
    ):
        additional.append((IM / name).relative_to(ROOT).as_posix())
    return old | hashes(additional, ROOT)


def stamp(name, value):
    assert not (HERE / (name + ".json")).exists()
    save(name, {"utc": now(), **value})


def lock():
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert not any(
        q in names
        for q in (
            "geometry-2020.json",
            "paths.json",
            "ranking.json",
            "geometry-2022.json",
        )
    )
    assert "design.md" in names and "inputs.json" in names
    stamp(
        "pre",
        {"files": hashes(names), "dependencies": dependencies(), "inputs": inputs()},
    )


def check():
    p = read("pre")
    assert p["dependencies"] == dependencies()
    assert p["inputs"] == inputs()
    assert hashes(p["files"]) == p["files"]


def measure():
    return hashes(
        [
            "pre.json",
            "paths.json",
            "synthetic.json",
            "topology.json",
            "geometry-2020.json",
            "ranking.json",
        ]
    )


def choose():
    check()
    assert not (HERE / "geometry-2022.json").exists()
    stamp("chosen", {"files": measure()})


def selected():
    check()
    assert read("chosen")["files"] == measure()


def transfer():
    return hashes(["chosen.json", "geometry-2022.json", "transfer.json"])


def scored():
    selected()
    stamp("evaluated", {"files": transfer()})


def complete():
    selected()
    assert read("evaluated")["files"] == transfer()


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
