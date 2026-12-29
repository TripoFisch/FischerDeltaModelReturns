"""Before and after verification of the numerical study decisions."""

import sys

from vx_lock import check, deps
from vx_sources import CACHE, HERE, digest, read, write


def scripts():
    return {p.name: digest(p) for p in sorted(HERE.glob("vx_*.py"))}


def lock():
    check()
    assert not any(CACHE.iterdir())
    write(
        HERE / "analysis-lock.json",
        {"files": scripts(), "protocol": digest(HERE / "pre.json")},
    )


def close():
    check()
    signed = read("analysis-lock")
    current = scripts()
    initial = signed["files"]
    change = {
        k: {"before": initial.get(k), "new": v}
        for k, v in current.items()
        if initial.get(k) != v
    }
    raw_files = {"SVRAW/" + k: v for k, v in read("pre")["archive"].items()}
    for p in sorted(CACHE.iterdir()):
        assert p.name.startswith("public-") and p.suffix in (".receipt", ".bin")
        raw_files["SCR/" + p.name] = digest(p)
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    write(
        HERE / "evaluated.json",
        {
            "files": files,
            "inputs": raw_files,
            "initial_script_changes": change,
            "dependencies": deps(),
        },
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["lock"]:
        lock()
    elif sys.argv[1:] == ["close"]:
        close()
    else:
        raise RuntimeError("lock or close")
