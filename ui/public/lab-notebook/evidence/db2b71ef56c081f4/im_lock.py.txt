"""Freeze the planned observations, inputs, methods and evaluated comparisons."""

from __future__ import annotations

import sys

from im_sources import (
    HERE,
    ID,
    ROOT,
    digest,
    earlier,
    inputs,
    now,
    read,
    receipts,
    save,
)


def hashes(names, base=HERE):
    return {name: digest(base / name) for name in sorted(names)}


def dependencies():
    prior = earlier("pre")["dependencies"]
    assert hashes(prior, ROOT) == prior
    names = [
        "python/fdmr_runner/geometry.py",
        "python/fdmr_plugins/river_routing/centreline.py",
        "python/fdmr_runner/publish.py",
        "python/fdmr_runner/region.py",
    ]
    for suffix in (
        "sources.json",
        "identity.json",
        "locations.json",
        "pre.json",
        "id_location.py",
        "id_sources.py",
        "id_closure.py",
        "id_intervals.py",
    ):
        names.append((ID / suffix).relative_to(ROOT).as_posix())
    return prior | hashes(names, ROOT)


def documents():
    return {p.name for p in HERE.iterdir() if p.is_file()}


def raw():
    files = {}
    for _, p in receipts().values():
        for path in (p, p.with_suffix(".receipt")):
            files[path.name] = digest(path)
    return files


def stamp(name, data):
    assert name + ".json" not in documents()
    save(name, {"utc": now(), **data})


def start():
    assert not raw()
    names = documents()
    assert "registry.json" in names and "im_sources.py" in names
    stamp(
        "pre",
        {"files": hashes(names), "dependencies": dependencies(), "inputs": inputs()},
    )


def verify(key):
    d = read(key)
    assert d["files"] == hashes(d["files"])


def started():
    verify("pre")
    assert read("pre")["inputs"] == inputs()
    assert read("pre")["dependencies"] == dependencies()


def lock():
    started()
    assert raw()
    stamp("chosen", {"files": hashes(documents()), "imagery": raw()})


def selected():
    started()
    verify("chosen")
    assert read("chosen")["imagery"] == raw()


def scored():
    selected()
    names = documents() - set(read("chosen")["files"])
    stamp("evaluated", {"files": hashes(names)})


def complete():
    selected()
    verify("evaluated")


if __name__ == "__main__":
    {k.__name__: k for k in (start, started, lock, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
