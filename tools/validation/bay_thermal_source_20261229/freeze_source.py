"""Before first retrieval, bind choices, model, training, clocks and protocols."""

import json
import sys
from datetime import UTC, datetime

from collect_source import CHALLENGE, DEV, FIT, HERE, RAW, digest
from evaluate_source import OTHER, PRIMARY
from score_source import FLOW, THERMAL

BASE = HERE.parent / "bay_hybrid_20261228"
LOCK = HERE / "source-lock.json"
DRIVERS = (
    "air-history.json",
    "air-weights.json",
    "spring-inputs.json",
    "may-air-2023.json",
    "may-air-2024.json",
    *(f"air-{k}-{y}.json" for y in (DEV, *CHALLENGE) for k in ("daily", "extra")),
)


def content():
    earlier = [
        p
        for p in sorted(HERE.iterdir())
        if (
            p.name.endswith("_source.py")
            or p.name.endswith("-plan.md")
            or p.name == "source-fits.json"
            or (
                p.suffix in (".npz", ".json", ".zip")
                and any(p.stem.endswith(str(y)) for y in (*FIT, DEV))
            )
        )
    ]
    return {
        "fit": list(FIT),
        "development": DEV,
        "challenge": list(CHALLENGE),
        "primary": PRIMARY,
        "secondary": {k: list(v) for k, v in OTHER.items()},
        "temperature": list(THERMAL),
        "flow": list(FLOW),
        "source": {p.name: digest(p) for p in earlier},
        "regional_air": {k: digest(BASE / k) for k in DRIVERS},
    }


def verify():
    q = json.loads(LOCK.read_bytes())
    del q["utc"]
    assert content() == q, "Study changed after lock"


def create():
    assert not LOCK.exists()
    for y in CHALLENGE:
        assert not list(RAW.glob(f"{y}-*.json.gz"))
        assert not list(HERE.glob(f"*-{y}.*"))
    q = content()
    assert len(q["source"]) >= 30
    q["utc"] = datetime.now(UTC).isoformat()
    with LOCK.open("x") as w:
        json.dump(q, w, indent=1)
        w.write("\n")
    print(q["utc"], digest(LOCK))


if __name__ == "__main__":
    if sys.argv[1:] == ["create"]:
        create()
    elif sys.argv[1:] != ["verify"]:
        raise ValueError("Use verify. Creation only precedes the original challenge.")
    verify()
