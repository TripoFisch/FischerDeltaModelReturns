"""Persist code and development output before opening the earlier calendar."""

import sys
from datetime import UTC, datetime

from hx_sources import DN, HERE, LINE, PH, RAIN, ROOT, digest, inputs, read, save


def hashes(names, folder=HERE):
    return {k: digest(folder / k) for k in sorted(names)}


def dependencies():
    import ph_sources

    first = ph_sources.read("pre")["dependencies"]
    assert hashes(first, ROOT) == first
    plus = [
        PH / n
        for n in (
            "pre.json",
            "ph_sources.py",
            "ph_model.py",
            "ph_metrics.py",
            "ph_issues.py",
            "controls.json",
            "sources.json",
            "ranking.json",
            "issues-early-hefs-chain.json",
            "issues-late-hefs-chain.json",
            "issues-early-det-chain.json",
            "issues-late-det-chain.json",
        )
    ]
    plus.extend(
        [
            ROOT / "python/fdmr_plugins/river_routing/centreline.py",
            DN / "crosswalk.json",
            DN / "cdec-check.json",
            RAIN / "cnrfc-check.json",
            LINE,
        ]
    )
    return first | hashes([p.relative_to(ROOT).as_posix() for p in plus], ROOT)


def stamp(key, row):
    assert not (HERE / (key + ".json")).exists()
    save(key, {"utc": datetime.now(UTC).isoformat(), **row})


def lock():
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert (
        "design.md" in names
        and "synthetic.json" in names
        and "selection.json" not in names
    )
    assert not list(HERE.glob("scores-*.json"))
    stamp(
        "pre",
        {
            "files": hashes(names),
            "dependencies": dependencies(),
            "inputs": inputs("development"),
        },
    )


def check():
    p = read("pre")
    assert p["dependencies"] == dependencies() and p["inputs"] == inputs("development")
    assert p["files"] == hashes(p["files"])


def outputs(g):
    return [
        "audit-" + g + ".json",
        *[
            x + "-" + g + "-" + y + ".json"
            for x in ("scores", "ledger")
            for y in ("det", "hefs")
        ],
    ]


def dev():
    return hashes(["pre.json", "selection.json", *outputs("early"), *outputs("late")])


def choose():
    check()
    assert not any((HERE / k).exists() for k in outputs("reverse"))
    stamp("chosen", {"files": dev(), "option": read("selection")["label"]})


def selected():
    check()
    assert read("chosen")["files"] == dev()
    assert read("chosen")["option"] == read("selection")["label"]


def transfer():
    return hashes(["chosen.json", *outputs("reverse")])


def scored():
    selected()
    stamp("evaluated", {"files": transfer(), "inputs": inputs("reverse")})


def complete():
    selected()
    assert read("evaluated")["files"] == transfer()
    assert read("evaluated")["inputs"] == inputs("reverse")


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
