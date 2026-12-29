"""Lock candidates and inputs before opening the late-season FRA observations."""

import json
import sys
from datetime import UTC, datetime

from feather_inputs import (
    BIO,
    CACHE,
    HERE,
    HY,
    OBS,
    THERMAL,
    WEATHER,
    digest,
    read,
    save,
)

LOCK = HERE / "before.json"


def prior():
    files = []
    for r in (BIO, THERMAL):
        files.extend(r.glob("*.py"))
        files.append(r / "receipts.json")
    for k in ("choice", "identity", "memory-fits", "riffle-fits", "scenes", "offset"):
        files.append(BIO / (k + ".json"))
    for y in (2021, 2022, 2023, 2024, 2026):
        files.append(BIO / f"riffle-{y}.json")
        files.append(THERMAL / f"water-{y}.npz")
        if y >= 2023:
            files.extend(HY / f"{name}-{y}.json" for name in ("air-daily", "air-extra"))
            if y < 2026:
                files.append(HY / f"may-air-{y}.json")
    files.extend(
        [
            HY / "air-history.json",
            HY / "spring-inputs.json",
            THERMAL / "source-fits.json",
        ]
    )
    return {p.relative_to(HERE.parent).as_posix(): digest(p) for p in sorted(files)}


def create():
    assert not LOCK.exists()
    assert not any((HERE / f"fetched-{y}.json").exists() for y in (2024, 2026))
    assert not any(CACHE.glob("season-202[46]-*.bin"))
    assert all(
        (HERE / f"supplied-{y}{d}.json").is_file()
        for y in (2023, 2024, 2026)
        for d in WEATHER
        if str(y) + d != "20260831"
    )
    assert len(list(CACHE.glob("sw-*.bin"))) == 11 * 45 + 2
    assert read("unsupported-20260831")["reason"] == "field byte limit"
    assert sum(p.stat().st_size for p in CACHE.glob("sw-*.bin")) <= 80000000
    assert sum(p.stat().st_size for p in CACHE.glob("older-*.bin")) <= 30000000
    files = {
        p.name: digest(p)
        for p in sorted(HERE.iterdir())
        if p.suffix in (".py", ".md", ".json")
    }
    inputs = {
        p.name: digest(p)
        for p in sorted(CACHE.iterdir())
        if p.suffix in (".bin", ".receipt")
    }
    earlier = {
        p.name: digest(p)
        for p in sorted(OBS.iterdir())
        if p.name.startswith(("fra-", "S2"))
    }
    q = {
        "utc": datetime.now(UTC).isoformat(),
        "study": files,
        "inputs": inputs,
        "earlier": earlier,
        "prior": prior(),
        "physical": read("selection")["picked"],
        "analogue": read("pair-choice")["selections"],
        "followups": {
            k: read(k + "-choice")["method"]
            for k in ("shape", "light", "signal", "tail")
        },
    }
    save("before", q)
    print(q["utc"], digest(LOCK), q["analogue"], q["followups"])


def check():
    q = read("before")
    for k, h in q["study"].items():
        assert digest(HERE / k) == h, k
    for k, h in q["inputs"].items():
        assert digest(CACHE / k) == h, k
    for k, h in q["earlier"].items():
        assert digest(OBS / k) == h, k
    for k, h in q["prior"].items():
        assert digest(HERE.parent / k) == h, k
    limit = datetime.fromisoformat(q["utc"]).timestamp()
    for f in CACHE.glob("*.receipt"):
        t = json.loads(f.read_bytes())["retrieved"]
        if f.name.startswith(("season-2024", "season-2026")):
            assert t > limit
        else:
            assert t < limit


if __name__ == "__main__":
    if sys.argv[1:] == ["create"]:
        create()
    elif sys.argv[1:]:
        raise ValueError("Unknown action")
    check()
