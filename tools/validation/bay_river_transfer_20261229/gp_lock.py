"""Freeze the full numerical comparison before opening the new sites."""

from __future__ import annotations

import sys

from ax_sources import inputs
from ax_sources import read as original
from im_sources import CACHE, digest

from gp_sources import AX, HERE, ROOT, imagery, now, read, save


def hashes(names, folder=HERE):
    return {k: digest(folder / k) for k in sorted(names)}


def dependencies():
    d = original("pre")["dependencies"]
    assert hashes(d, ROOT) == d
    names = [
        "ax_" + name + ".py"
        for name in ("line", "width", "time", "valid", "physics", "sources")
    ]
    names += ["projection.json", "pre.json", "chosen.json", "ranking.json"]
    return d | hashes([(AX / n).relative_to(ROOT).as_posix() for n in names], ROOT)


def stamp(name, values):
    assert not (HERE / (name + ".json")).exists()
    save(name, {"utc": now(), **values})


def lock():
    assert not list(CACHE.glob("ind-*"))
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert (
        "design.md" in names and "registry.json" in names and "paths.json" not in names
    )
    stamp(
        "pre",
        {"files": hashes(names), "dependencies": dependencies(), "inputs": inputs()},
    )


def check():
    src = read("pre")
    assert src["inputs"] == inputs() and src["files"] == hashes(src["files"])
    assert src["dependencies"] == dependencies()


def trained():
    return hashes(
        [
            "pre.json",
            "observations-2020.json",
            "synthetic.json",
            "paths.json",
            "topology.json",
        ]
    )


def choose():
    check()
    assert not list(CACHE.glob("ind-*-2022.*"))
    stamp("chosen", {"files": trained(), "images": imagery(2020), "method": "center"})


def selected():
    check()
    s = read("chosen")
    assert s["files"] == trained() and s["images"] == imagery(2020)
    assert s["method"] == original("ranking")["chosen"] == "center"


def transfer():
    return hashes(
        ["chosen.json", "observations-2022.json", "transfer.json", "effects.json"]
    )


def scored():
    selected()
    stamp("evaluated", {"files": transfer(), "images": imagery(2022)})


def complete():
    selected()
    t = read("evaluated")
    assert t["files"] == transfer() and t["images"] == imagery(2022)


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
