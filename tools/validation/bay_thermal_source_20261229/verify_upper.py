"""Record and verify the public study and the separate acquisition cache."""

import json
import platform
import sys

import numpy as np

from collect_source import HERE, digest
from freeze_source import LOCK, verify


def receipt():
    source = HERE.parent / "bay_heatwaves_20261229" / "receipts.json"
    items = [
        p for p in sorted(HERE.iterdir()) if p.is_file() and p.name != "receipts.json"
    ]
    return {
        "date": "2026-12-29",
        "python": platform.python_version(),
        "numpy": np.__version__,
        "lock": digest(LOCK),
        "delta_receipt": digest(source),
        "files": {
            p.name: digest(p) for p in items if p.suffix in (".json", ".py", ".md")
        },
        "separate": {p.name: digest(p) for p in items if p.suffix in (".npz", ".zip")},
    }


def main():
    target = HERE / "receipts.json"
    if sys.argv[1:] == ["stamp"]:
        verify()
        target.write_text(json.dumps(receipt(), indent=1) + "\n")
    recorded = json.loads(target.read_bytes())
    assert digest(LOCK) == recorded["lock"]
    groups = ["files"]
    if sys.argv[1:] == ["all"]:
        verify()
        groups.append("separate")
        assert (
            digest(HERE.parent / "bay_heatwaves_20261229" / "receipts.json")
            == recorded["delta_receipt"]
        )
    for group in groups:
        for key, value in recorded[group].items():
            assert digest(HERE / key) == value, key
        print(group, len(recorded[group]))


if __name__ == "__main__":
    main()
