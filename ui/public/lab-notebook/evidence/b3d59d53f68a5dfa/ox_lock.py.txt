"""Freeze the numerical alternatives before scoring the archived later year."""

from __future__ import annotations

import sys
from datetime import UTC, datetime

import hp_lock

from ox_map import CACHE, HERE, ROOT, digest, read, receipts, save
from ox_sources import cache


def hashes(names, folder=HERE):
    return {k: digest(folder / k) for k in sorted(names)}


def dependencies():
    paths = [
        "crates/fdmr-math/src/fate.rs",
        "crates/fdmr-math/src/biology.rs",
        "crates/fdmr-py/src/biology_bindings.rs",
        "regions/sf-bay-delta/fishing.toml",
        "python/fdmr_plugins/biology/fishing.py",
    ]
    ref = {
        "bay_habitat_path_20261229": ("hp_measures.py", "hp_sources.py", "hp_lock.py"),
        "bay_feather_outlets_20261229": (
            "identity.json",
            "support-2024.json",
            "support-2026.json",
        ),
        "bay_survey_aerial_20261229": ("im_sources.py",),
    }
    paths += [f"tools/validation/{k}/{n}" for k, v in ref.items() for n in v]
    return hashes(paths, ROOT) | hp_lock.dependencies()


def inputs(y):
    log = {"cdec/" + p.name: digest(p) for p in cache(y).values()}
    if y == 2024:
        for k in receipts():
            for ext in ("bin", "receipt"):
                filename = k + "." + ext
                log["map/" + filename] = digest(CACHE / filename)
    return log


def seal(key, data):
    assert not (HERE / (key + ".json")).exists()
    save(key, {"utc": datetime.now(UTC).isoformat(), **data})


def lock():
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert all(
        k in names for k in ("path.json", "design.md", "imagery.json", "synthetic.json")
    )
    assert "selection.json" not in names and not list(HERE.glob("oxygen-*.json"))
    seal(
        "pre",
        {
            "files": hashes(names),
            "dependencies": dependencies(),
            "inputs": inputs(2024),
        },
    )


def check():
    p = read("pre")
    assert p["dependencies"] == dependencies() and p["files"] == hashes(p["files"])
    assert p["inputs"] == inputs(2024)


def output(y):
    return [
        f"{k}-{y}.json"
        for k in (
            "support",
            "lags",
            "water",
            "oxygen",
            "warning",
            "july",
            "stress",
            "replacement",
            "decision",
        )
    ]


def trained():
    return hashes(["pre.json", "selection.json", "historical.json", *output(2024)])


def choose():
    check()
    assert not any((HERE / f).exists() for f in output(2026))
    seal("chosen", {"files": trained(), "choice": read("selection")})


def selected():
    check()
    c = read("chosen")
    assert c["choice"] == read("selection") and c["files"] == trained()


def tested():
    return hashes(["chosen.json", "coverage.json", *output(2026)])


def scored():
    selected()
    assert (
        read("selection")
        == read("decision-2024")["selection"]
        == read("decision-2026")["selection"]
    )
    seal("evaluated", {"files": tested(), "inputs": inputs(2026)})


def complete():
    selected()
    s = read("evaluated")
    assert s["files"] == tested() and s["inputs"] == inputs(2026)


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
