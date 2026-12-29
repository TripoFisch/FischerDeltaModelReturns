"""Freeze options, then select on January to March and unlock later flow."""

from __future__ import annotations

import sys

from ph_sources import AX, DN, HERE, RAIN, ROOT, SV, digest, inputs, now, read, save


def hashes(names, folder=HERE):
    return {n: digest(folder / n) for n in sorted(names)}


def dependencies():
    paths = [
        ROOT / ("python/fdmr_plugins/river_routing/" + n + ".py")
        for n in ("model", "channel", "fields")
    ]
    paths += [
        ROOT / "python/fdmr_adapters/usgs.py",
        SV / "sv_measure.py",
        SV / "sv_sources.py",
        SV / "chosen.json",
        AX / "projection.json",
        DN / "lag-fit.json",
        DN / "winter-fit.json",
        DN / "lateral_route.py",
        DN / "cdec-test.json",
        DN / "cdec-dev.json",
        DN / "cnrfc-test.json",
        RAIN / "cnrfc-dev.json",
    ]
    return hashes([p.relative_to(ROOT).as_posix() for p in paths], ROOT)


def stamp(name, value):
    assert not (HERE / (name + ".json")).exists()
    save(name, {"utc": now(), **value})


def lock():
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert (
        "design.md" in names and "controls.json" in names and "synthetic.json" in names
    )
    assert not any(
        x in names
        for x in ("ranking.json", "measured-early.json", "measured-late.json")
    )
    stamp(
        "pre",
        {"files": hashes(names), "dependencies": dependencies(), "inputs": inputs()},
    )


def check():
    p = read("pre")
    assert p["dependencies"] == dependencies()
    assert p["inputs"] == inputs()
    assert p["files"] == hashes(p["files"])


def output(group):
    names = ["measured", "measured-risk", "balances", "weirs", "audit", "gate"]
    paths = [n + "-" + group + ".json" for n in names]
    for product in ("det", "hefs"):
        key = group + "-" + product
        paths.append("water-" + key + ".json")
        paths.extend(
            n + "-" + key + "-" + d + ".json"
            for n in ("issues", "risk")
            for d in ("local", "chain")
        )
    return paths


def measure():
    return hashes(["pre.json", "ranking.json", *output("early")])


def choose():
    check()
    assert not (HERE / "measured-late.json").exists()
    stamp("chosen", {"files": measure(), "method": read("ranking")["contender"]})


def selected():
    check()
    assert read("chosen")["files"] == measure()
    assert read("chosen")["method"] == read("ranking")["contender"]


def transfer():
    return hashes(["chosen.json", *output("late")])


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
