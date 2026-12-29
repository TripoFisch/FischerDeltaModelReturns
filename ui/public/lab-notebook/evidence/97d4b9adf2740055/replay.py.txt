"""Prepare an independent, read-only replay from byte-verified public products.

Keep current acquisition receipts intact. Make the original provenance
available alongside the exact bytes in a separate offline scratch directory.
"""

import hashlib
import json
import os
import sys
from pathlib import Path


def sha(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def stage(acquired, dest):
    archived = json.loads(Path("support.json").read_bytes())["sources"]
    assert dest.name == "raw" and dest.parent.name == "bed-observed"
    assert acquired.is_dir() and acquired.resolve() != dest.resolve()
    assert not dest.exists()
    current = {}
    for name, origin in archived.items():
        assert name == Path(name).name
        live = json.loads((acquired / (name + ".proof")).read_bytes())
        data = acquired / name
        assert all(live[k] == origin[k] for k in ("url", "size", "sha256")), name
        assert (
            data.stat().st_size == origin["size"] and sha(data) == origin["sha256"]
        ), name
        current[name] = live
    dest.mkdir()
    for name, origin in archived.items():
        (dest / name).symlink_to((acquired / name).resolve())
        (dest / (name + ".proof")).write_text(json.dumps(origin, indent=2))
    with (dest / "reacquired.json").open("x") as fp:
        json.dump(current, fp, indent=2)
    print(
        "Verified",
        len(archived),
        "public observation files against their archived identities.",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    stage(Path(sys.argv[1]), Path(os.environ["ST"]) / "raw")
