"""Validate isolated Rust test binaries and record the build fingerprints."""

from pathlib import Path
import hashlib
import json
import re
import os


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check():
    folder = Path(os.environ["RESEARCH"]) / "build"
    data = {}
    for tag in ("valve", "inertia", "pressure"):
        original = folder / tag / "fdmr_py.so"
        rebuild = folder / ("separate-" + tag) / "release/libfdmr_py.so"
        assert digest(original) == digest(rebuild)
        result = re.findall(
            "test result: ok[.] (.+)", (folder / (tag + "-isolated.log")).read_text()
        )
        assert all("0 failed" in row for row in result) and result
        data[tag] = dict(
            shared_object=digest(original),
            isolated=digest(rebuild),
            source=digest(folder / tag / "crates/fdmr-math/src/saint_venant/mod.rs"),
            tests=[v.split(" finished")[0].rstrip() for v in result],
        )
    dst = Path(__file__).with_name("solver-builds.json")
    dst.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    check()
