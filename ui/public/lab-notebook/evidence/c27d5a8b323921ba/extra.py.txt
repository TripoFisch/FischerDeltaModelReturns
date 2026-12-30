"""Fetch just the two missing public quality masks into separate private scratch."""

import json
import sys
from hashlib import sha256
from pathlib import Path

from catalog import cache, scenes
from fetch import fetch


def main():
    receipt = json.loads((Path(__file__).parent / "fields.json").read_bytes())
    expected = receipt["photos"]
    prior = json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "new_hope_events_20261230/imagery.json"
        ).read_bytes()
    )
    assert sha256(cache.read_bytes()).hexdigest() == prior["catalog_sha256"]
    folder = Path(sys.argv[1])
    assert not folder.resolve().is_relative_to(Path(__file__).resolve().parents[3])
    for day in ["1986-03-14", "1986-03-30"]:
        item = next(x for x in scenes if x["id"] == expected[day]["item"])
        path = fetch(item, "cloud_qa")
        print(
            day,
            path.name,
            path.stat().st_size,
            sha256(path.read_bytes()).hexdigest(),
            flush=True,
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
