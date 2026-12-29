"""Verify source identities before fetching the transfer observations."""

from __future__ import annotations

import sys

import hp_lock

from of_fetch import CACHE, HERE, ROOT, digest, now, read, save
from of_sources import hp, inputs


def hashes(names, folder=HERE):
    return {k: digest(folder / k) for k in sorted(names)}


def dependencies():
    names = [
        hp.HERE / n
        for n in ("hp_sources.py", "hp_measures.py", "hp_lock.py", "seasonal.json")
    ]
    names.extend(
        hp.BIO / p for p in ("predict_spawn.py", "hour_spawn.py", "score_spawn.py")
    )
    names.extend(
        hp.TS / p for p in ("dynamic_source.py", "fit_source.py", "source-fits.json")
    )
    return hp_lock.dependencies() | hashes(
        [p.relative_to(ROOT).as_posix() for p in names], ROOT
    )


def files(stage):
    log = hp.inputs(stage)
    for group in ("sites", 2023, 2024) if stage == "development" else (2026,):
        for key, val in inputs(group).items():
            log["branch/" + key + ".bin"] = val["sha256"]
            log["branch/" + key + ".receipt"] = digest(CACHE / (key + ".receipt"))
    return log


def seal(key, data):
    assert not (HERE / (key + ".json")).exists()
    save(key, {"utc": now(), **data})


def lock():
    assert not list(CACHE.glob("branch-2026-*"))
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert all(
        k in names
        for k in (
            "identity.json",
            "design.md",
            "synthetic.json",
            "support-2023.json",
            "support-2024.json",
        )
    )
    assert "selection.json" not in names
    seal(
        "pre",
        {
            "files": hashes(names),
            "dependencies": dependencies(),
            "inputs": files("development"),
        },
    )


def check():
    p = read("pre")
    assert p["dependencies"] == dependencies() and p["files"] == hashes(p["files"])
    assert p["inputs"] == files("development")


def output(y):
    return [
        f"{k}-{y}.json"
        for k in ("support", "balance", "periods", "trials", "scores", "diagnostics")
    ]


def trained():
    return hashes(["pre.json", "selection.json", *output(2023), *output(2024)])


def choose():
    check()
    assert not list(CACHE.glob("branch-2026-*"))
    assert (
        read("selection")
        == read("trials-2023")["choice"]
        == read("trials-2024")["choice"]
    )
    seal("chosen", {"files": trained(), "choice": read("selection")})


def selected():
    check()
    c = read("chosen")
    assert c["choice"] == read("selection") and c["files"] == trained()


def tested():
    return hashes(["chosen.json", *output(2026)])


def scored():
    selected()
    assert read("selection") == read("trials-2026")["choice"]
    assert min(p["retrieved"] for p in inputs(2026).values()) > read("chosen")["utc"]
    seal("evaluated", {"files": tested(), "inputs": files("transfer")})


def complete():
    selected()
    s = read("evaluated")
    assert s["files"] == tested() and s["inputs"] == files("transfer")


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
