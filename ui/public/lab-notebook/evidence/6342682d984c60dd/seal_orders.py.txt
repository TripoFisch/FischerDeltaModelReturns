"""Freeze the development paths and selection before retrieving challenge outcomes."""

import json
import sys
from datetime import UTC, datetime

from orders_source import CACHE, FIRST, HERE, PREVIOUS, PRIOR, digest, read, save

LOCK = HERE / "before.json"


def prior():
    files = []
    for root in (PREVIOUS, FIRST):
        files.extend(root.glob("*.py"))
        files.append(root / "receipts.json")
    for k in ("dev", "test", "check"):
        files.append(PREVIOUS / ("cdec-" + k + ".json"))
        for root in (PREVIOUS, FIRST):
            p = root / ("cnrfc-" + k + ".json")
            if p.exists():
                files.append(p)
    files.extend(
        PREVIOUS / k for k in ("lag-fit.json", "winter-fit.json", "release-check.json")
    )
    return {p.relative_to(HERE.parent).as_posix(): digest(p) for p in sorted(files)}


def create():
    assert not LOCK.exists()
    assert not list(CACHE.glob("new-*")) and not list(CACHE.glob("2026*"))
    assert not list(HERE.glob("*-new.json")) and not list(HERE.glob("*challenge*"))
    files = [p for p in sorted(HERE.iterdir()) if p.suffix in (".py", ".json", ".md")]
    inputs = [
        p for p in sorted(CACHE.iterdir()) if p.suffix in (".bin", ".receipt", ".npz")
    ]
    out = {
        "utc": datetime.now(UTC).isoformat(),
        "study": {p.name: digest(p) for p in files},
        "prior": prior(),
        "input": {p.name: digest(p) for p in inputs},
        "earlier_rain": {
            k: digest(PRIOR / (k + ".npz")) for k in ("check", "dev", "test")
        },
        "choices": {k: v["method"] for k, v in read("choices").items()},
        "ready": read("ready")["method"],
    }
    save("before", out)
    print(out["utc"], digest(LOCK), out["choices"], out["ready"])


def check():
    q = read("before")
    for k, h in q["study"].items():
        assert digest(HERE / k) == h, k
    for k, h in q["input"].items():
        if k.endswith(".npz") and not (CACHE / k).is_file():
            continue
        assert digest(CACHE / k) == h, k
    for k, h in q["prior"].items():
        assert digest(HERE.parent / k) == h, k
    for k, h in q["earlier_rain"].items():
        assert digest(PRIOR / (k + ".npz")) == h, k
    origin = datetime.fromisoformat(q["utc"]).timestamp()
    for f in CACHE.glob("*.receipt"):
        t = json.loads(f.read_bytes())["retrieved"]
        if f.name.startswith(("new-", "2026")):
            assert t > origin
        else:
            assert t < origin


if __name__ == "__main__":
    if sys.argv[1:] == ["create"]:
        create()
    elif sys.argv[1:]:
        raise ValueError("Unknown option.")
    check()
