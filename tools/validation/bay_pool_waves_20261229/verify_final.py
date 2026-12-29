"""Check the complete receipt, including the separately registered local plans."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from verify_pool import (
    HERE,
    LEDGER,
    dependencies,
    digest,
    file_set,
    inputs,
    links,
    versions,
)


def read(key):
    return json.loads((HERE / (key + ".json")).read_bytes())


def verify_followups():
    # Restore the pre-format lines in memory to confirm the seal on the
    # original follow-ups. Never execute material in the change ledger.
    corrections = read("formatting")
    sig = read("supplement")
    for name, original in sig["files"].items():
        assert Path(name).name == name and not (HERE / name).is_symlink()
        if name not in corrections["scripts"]:
            assert digest(HERE / name) == original
            continue
        diff = corrections["scripts"][name]
        assert digest(HERE / name) == diff["delivered"]
        lines = (HERE / name).read_text(encoding="utf8").splitlines(keepends=True)
        for start, end, old in reversed(diff["original_slices"]):
            assert 0 <= start <= end <= len(lines)
            lines[start:end] = old
        assert sha256("".join(lines).encode()).hexdigest() == original
    for tag, prior in corrections["results"].items():
        assert Path(tag).name == tag and digest(HERE / tag) == prior


def verify(mode):
    assert mode in ("public", "input", "all", "guest")
    receipt = json.loads(LEDGER.read_bytes())
    links()
    verify_followups()
    found = file_set()
    plans = read("supplement")["separate_host_plans"] | read("recovery")["plans"]
    for name, h in plans.items():
        assert Path(name).name == name and name.endswith("-plan.md")
        p = HERE / name
        if mode != "guest" or p.exists():
            assert not p.is_symlink() and digest(p) == h, name
            found.pop(name, None)
    assert found == receipt["files"]
    if mode != "public":
        assert dependencies() == receipt["dependencies"]
        assert inputs() == receipt["separate"]
    if mode in ("guest", "all"):
        assert versions() == receipt["software"]
    print(
        mode,
        len(found),
        "study files and",
        len(plans),
        "linked supplemental plan hashes",
    )


if __name__ == "__main__":
    verify(sys.argv[1])
