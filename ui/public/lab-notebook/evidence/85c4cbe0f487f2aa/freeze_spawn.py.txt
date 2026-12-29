"""Lock selections and numerical paths before retrieving the new station outcomes."""

import sys
from datetime import UTC, datetime

from spawn_inputs import CACHE, ROOT, THERMAL, digest, read, save

FILE = ROOT / "before.json"


def sources():
    files = [*ROOT.glob("*.py"), *ROOT.glob("*-plan.md"), *ROOT.glob("*2023.json")]
    for name in (
        "identity",
        "choice",
        "bank-choice",
        "local-air",
        "stations",
        "riffle-2021",
        "riffle-2022",
        "riffle-fits",
        "memory-fits",
        "gauge-audit",
        "usgs-audit",
        "water-check",
        "offset",
        "scenes",
    ):
        files.append(ROOT / (name + ".json"))
    return {p.name: digest(p) for p in sorted(files)}


def prior():
    hy = ROOT.parent / "bay_hybrid_20261228"
    rain = ROOT.parent / "bay_tributary_rain_20261229"
    paths = [
        THERMAL / "receipts.json",
        THERMAL / "source-fits.json",
        rain / "receipts.json",
        hy / "air-history.json",
        hy / "spring-inputs.json",
    ]
    for y in (2023, 2024, 2026):
        paths.extend(hy / (s + str(y) + ".json") for s in ("air-daily-", "air-extra-"))
        if y != 2026:
            paths.append(hy / f"may-air-{y}.json")
    paths.extend(THERMAL.glob("*.py"))
    for y in (2021, 2022, 2023, 2024, 2026):
        paths.append(THERMAL / f"water-{y}.npz")
    return {p.relative_to(ROOT.parent).as_posix(): digest(p) for p in sorted(paths)}


def create():
    assert not FILE.exists()
    for y in (2024, 2026):
        assert not list(CACHE.glob(f"fra-{y}-*"))
        assert not (ROOT / f"riffle-{y}.json").exists()
    lock = {
        "utc": datetime.now(UTC).isoformat(),
        "study": sources(),
        "prior": prior(),
        "selected": read("choice")["selected"],
        "bank": read("bank-choice")["method"],
    }
    save("before", lock)
    print(lock["utc"], digest(FILE))


def verify():
    q = read("before")
    for k, h in q["study"].items():
        assert digest(ROOT / k) == h, k
    for k, h in q["prior"].items():
        assert digest(ROOT.parent / k) == h, k
    for y in (2024, 2026):
        for file in CACHE.glob(f"fra-{y}-*.receipt"):
            import json

            assert (
                json.loads(file.read_bytes())["retrieved"]
                > datetime.fromisoformat(q["utc"]).timestamp()
            )


if __name__ == "__main__":
    if sys.argv[1:] == ["create"]:
        create()
    elif sys.argv[1:]:
        raise ValueError("Unknown option.")
    verify()
