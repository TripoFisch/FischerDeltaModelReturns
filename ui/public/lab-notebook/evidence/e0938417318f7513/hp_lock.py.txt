"""Lock 2023 residuals and 2024 selection before recalculating 2026 risks."""

import sys
from datetime import UTC, datetime

from hp_sources import BIO, GRID, HERE, HY, ROOT, TS, digest, inputs, read, save


def hashes(names, folder=HERE):
    return {n: digest(folder / n) for n in sorted(names)}


def dependencies():
    names = [
        BIO / n
        for n in (
            "prepare_spawn.py",
            "spawn_inputs.py",
            "collect_spawn.py",
            "receipts.json",
            "choice.json",
            "riffle-fits.json",
        )
    ]
    names.extend(
        [
            TS / n
            for n in (
                "source_hours.py",
                "forcing_source.py",
                "collect_source.py",
                "receipts.json",
            )
        ]
    )
    names.extend([GRID / "gridley_issued.py", GRID / "gridley_sources.py"])
    for y in (2023, 2024, 2026):
        names.extend(
            [
                BIO / f"riffle-{y}.json",
                GRID / f"clock-{y}.json",
                GRID / f"issued-{y}.json",
            ]
        )
        names.extend(
            [
                HY / f"air-daily-{y}.json",
                HY / f"air-extra-{y}.json",
                HY / ("spring-inputs.json" if y == 2026 else f"may-air-{y}.json"),
            ]
        )
    return hashes([p.relative_to(ROOT).as_posix() for p in names], ROOT)


def stamp(key, value):
    assert not (HERE / (key + ".json")).exists()
    save(key, {"utc": datetime.now(UTC).isoformat(), **value})


def lock():
    names = [p.name for p in HERE.iterdir() if p.is_file()]
    assert (
        "design.md" in names and "synthetic.json" in names and "seasonal.json" in names
    )
    assert "selection.json" not in names and not list(HERE.glob("temperature-*.json"))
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
    assert p["dependencies"] == dependencies()
    assert p["inputs"] == inputs("development")
    assert p["files"] == hashes(p["files"])


def outputs(y):
    return [
        k + f"-{y}.json"
        for k in (
            "support",
            "temperature",
            "hourly",
            "joint",
            "issued",
            "bounds",
            "sensors",
            "gate",
        )
    ]


def dev():
    return hashes(["pre.json", "selection.json", *outputs(2024)])


def choose():
    check()
    assert not any((HERE / n).exists() for n in outputs(2026))
    stamp("chosen", {"files": dev(), "choices": read("selection")})


def selected():
    check()
    assert read("chosen")["files"] == dev()
    assert read("chosen")["choices"] == read("selection")


def transfer():
    return hashes(["chosen.json", *outputs(2026)])


def scored():
    selected()
    stamp("evaluated", {"files": transfer(), "inputs": inputs("transfer")})


def complete():
    selected()
    assert read("evaluated")["files"] == transfer()
    assert read("evaluated")["inputs"] == inputs("transfer")


if __name__ == "__main__":
    {fn.__name__: fn for fn in (lock, check, choose, selected, scored, complete)}[
        sys.argv[1]
    ]()
    print(sys.argv[1], "verified")
