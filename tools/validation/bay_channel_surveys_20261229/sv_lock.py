"""Immutable source definition, chronological choice and post-score cutoff audit."""

import json
import sys
from datetime import UTC, datetime

from sv_sources import CACHE, HERE, PRIOR, REGION, ROOT, TRIES, digest, read, write

YEAR_FILES = (
    "scores",
    "known-width",
    "stress",
    "transport",
    "alternatives",
    "conditions",
    "neighbors",
)


def now():
    return datetime.now(UTC).isoformat()


def hashes(names, path=HERE):
    return {name: digest(path / name) for name in sorted(names)}


def deps():
    names = ["fdmr_plugins/river_routing/" + n for n in ("channel", "fields", "model")]
    names.extend(
        "fdmr_runner/" + n for n in ("region", "publish", "calibrate", "forecast")
    )
    names.extend(
        [
            "fdmr_plugins/registry",
            "fdmr_adapters/usgs",
            "fdmr_adapters/units",
            "fdmr_store/__init__",
            "tests/test_hindcast_forecast",
            "tests/test_publish_cycle",
        ]
    )
    paths = [
        ROOT / "python/pyproject.toml",
        REGION,
        PRIOR / "bay-audit.json",
        PRIOR / "flume_guarded_fit.py",
    ]
    paths.extend(ROOT / ("python/" + name + ".py") for name in names)
    paths.extend(REGION.with_name(n + ".json") for n in read("registry")["methods"])
    return hashes([p.relative_to(ROOT).as_posix() for p in paths], ROOT)


def lock():
    assert not list(CACHE.iterdir())
    names = [f.name for f in HERE.iterdir() if f.is_file()]
    assert len([n for n in names if n.endswith("-plan.md")]) == 28
    assert all(
        n in names
        for n in (
            "registry.json",
            "synthetic.json",
            "quadrature.json",
            "guarded-clock.json",
            "design.md",
        )
    )
    write(
        HERE / "pre.json",
        {"utc": now(), "files": hashes(names), "dependencies": deps()},
    )


def check():
    pre = read("pre")
    assert pre["files"] == hashes(pre["files"])
    assert pre["dependencies"] == deps()
    return pre


def stage_files(stage, years):
    groups = ["fits-unique", "fits-stored", "routing", "branches"]
    names = [g + "-" + stage + ".json" for g in groups]
    return names + [f"{group}-{year}.json" for group in YEAR_FILES for year in years]


def chosen_files():
    return hashes(
        [
            "pre.json",
            "sources.json",
            "development.json",
            "choice.json",
            "challenger.json",
            *stage_files("development", (2021, 2022)),
        ]
    )


def input_files():
    names = []
    rows = read("sources")["attempts"]
    assert 1 <= len(rows) <= TRIES
    for rec in rows:
        name = f"public-{rec['site']}-{rec['attempt']}"
        assert rec == json.loads((CACHE / (name + ".receipt")).read_bytes())
        assert (
            rec["body"] == name + ".bin"
            and digest(CACHE / rec["body"]) == rec["sha256"]
        )
        names.extend([name + ".receipt", name + ".bin"])
    assert set(names) == {
        p.name for p in CACHE.iterdir() if p.suffix in (".bin", ".receipt")
    }
    return hashes(names, CACHE)


def seal():
    pre = check()
    assert all(not (HERE / p).exists() for p in stage_files("test", (2023, 2024)))
    stamp = now()
    for rec in read("sources")["attempts"]:
        assert pre["utc"] < rec["utc"] < stamp
    write(
        HERE / "chosen.json",
        {"utc": stamp, "files": chosen_files(), "inputs": input_files()},
    )


def selected():
    check()
    frozen = read("chosen")
    assert chosen_files() == frozen["files"]
    assert input_files() == frozen["inputs"]


def final_files():
    return hashes(["chosen.json", *stage_files("test", (2023, 2024))])


def finish():
    selected()
    assert not (HERE / "risk.json").exists()
    write(HERE / "evaluated.json", {"utc": now(), "files": final_files()})


def complete():
    selected()
    last = read("evaluated")
    assert last["files"] == final_files() and read("chosen")["utc"] < last["utc"]


if __name__ == "__main__":
    functions = (lock, check, seal, selected, finish, complete)
    {f.__name__: f for f in functions}[sys.argv[1]]()
    print(sys.argv[1], "verified")
