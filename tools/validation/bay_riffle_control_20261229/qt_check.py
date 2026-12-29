"""Check the additional earlier-source members without replacing whole groups."""

import os
from pathlib import Path

from qt_source import EARLY, HERE, ROOT, RS, check, digest, protocol, read


def final():
    check("chosen")
    d = read("evaluated")
    original = protocol()
    # 'end' wrote the result inventory, then compared an entire nested
    # dictionary against one that necessarily lacked the later acquisitions.
    # Retain all original checks and require the exact 40 new hashes.
    raw = {
        k.removeprefix("SCR/"): v
        for k, v in read("evaluated", RS)["inputs"].items()
        if k.startswith("SCR/")
    }
    assert len(raw) == 40 and all(digest(EARLY / k) == v for k, v in raw.items())
    additions = {"RSRAW/" + k: v for k, v in raw.items()}
    assert not additions.keys() & original["inputs"].keys()
    original["inputs"].update(additions)
    ledger = RS / "evaluated.json"
    original["dependencies"][str(ledger.relative_to(ROOT))] = digest(ledger)
    assert {k: v for k, v in d.items() if k != "files"} == original
    for filename, h in d["files"].items():
        assert digest(HERE / filename) == h, filename
    for filename, h in d["dependencies"].items():
        assert digest(ROOT / filename) == h, filename
    for filename, h in d["inputs"].items():
        base, name = filename.split("/")
        assert digest(Path(os.environ[base]) / name) == h, filename
    print(
        "Verified original inputs plus 40 acquisition files",
        digest(HERE / "evaluated.json"),
    )


if __name__ == "__main__":
    final()
