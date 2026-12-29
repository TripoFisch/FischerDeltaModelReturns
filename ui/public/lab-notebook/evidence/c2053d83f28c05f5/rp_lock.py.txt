"""Seal the reporting code and calibration before inspecting the test scores."""

import sys
from datetime import UTC, datetime
from pathlib import Path

from rp_sources import CACHE, HERE, digest, read, save

NAME = "prior"


def lock():
    assert (
        not (HERE / "prior.json").exists()
        and not (HERE / "predictions-grade.json").exists()
    )
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    sources = {
        p.name: digest(p)
        for p in sorted(CACHE.iterdir())
        if p.suffix in (".bin", ".receipt")
    }
    assert len(sources) == 4
    assert read("schema")["workbook_counts"]["lab"] == 175
    record = {
        "utc": datetime.now(UTC).isoformat(),
        "description": "All public inputs acquired and structure audited. Calibrated on setups 1 to 11 before comparing test errors. Published fit not independent.",
        "files": files,
        "inputs": sources,
    }
    save(NAME, record)


def check():
    state = read(NAME)
    for section, base in [("files", HERE), ("inputs", CACHE)]:
        for name, value in state[section].items():
            assert Path(name).name == name and digest(base / name) == value, name
    print(state["utc"], len(state["files"]), len(state["inputs"]))


if __name__ == "__main__":
    assert sys.argv[1:] in (["check"], ["lock"])
    if sys.argv[1:] == ["lock"]:
        lock()
    check()
