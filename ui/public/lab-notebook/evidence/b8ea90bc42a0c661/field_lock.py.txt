"""Read only frozen predictions and preserve all controls before opening new labels."""

from datetime import datetime, timezone
import sys
from field_sources import HERE, CACHE, PREVIOUS, sha, read, emit
from inputs import PRIVATE as EARLIER


def frozen():
    lock = read(HERE / "lock.json")
    assert len(lock["days"]) == 24 and lock["days"] == sorted(
        read(HERE / "targets.json")["dates"]
    )
    assert lock["earlier"] == sha(PREVIOUS / "checks.json")
    for k, h in lock["files"].items():
        assert sha(HERE / k) == h
    return sha(HERE / "lock.json")


if __name__ == "__main__":
    if "freeze" in sys.argv:
        assert not (HERE / "lock.json").exists()
        targets = read(HERE / "targets.json")["dates"]
        assert (
            set(targets)
            == set(read(HERE / "masks.json")["dates"])
            == set(read(HERE / "spatial.json")["later"])
        )
        assert not any(
            any(root.glob(t["origin"] + "-*.npz"))
            for root in (CACHE, EARLIER)
            for t in targets.values()
        )
        assert not any(
            (HERE / name).exists() for name in ("support.json", "transfer.json")
        )
        pins = {
            t.name: sha(t)
            for t in HERE.iterdir()
            if t.suffix in (".py", ".md", ".json") and t.name != "README.md"
        }
        assert all(
            name in pins
            for name in [
                "field_images.py",
                "field_transfer.py",
                "spatial.json",
                "fields-newdates.md",
                "fields-redistribution.md",
            ]
        )
        emit(
            dict(
                files=pins,
                days=sorted(targets),
                utc=datetime.now(timezone.utc).isoformat(),
                earlier=sha(PREVIOUS / "checks.json"),
            ),
            "lock",
        )
    print(frozen())
