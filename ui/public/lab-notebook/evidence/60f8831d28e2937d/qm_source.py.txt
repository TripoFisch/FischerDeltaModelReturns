"""Frozen previous decisions only."""

import json
import sys
from pathlib import Path

from qk_source import digest
from qk_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QK = HERE.parent / "bay_riffle_volume_20261229"
QH = HERE.parent / "bay_riffle_hours_20261229"
QJ = HERE.parent / "bay_riffle_gaps_20261229"
YEARS = (2023, 2024, 2026)
PLANS = {
    "combine-plan.md": "40a80435933ccf753254c1453e7ebef93bb6de2181004850bc39ae9499455d40",
    "hours-plan.md": "e65d393fd3a8ab598c266996ec3c2574f6212f9fe7671c40ab556910b10e1977",
    "transfer-plan.md": "49d2552bd2287f6e0bcbd7f073aeacb6dc00f421ceaffd62f8d9a84a01e5ffe0",
    "uncertainty-plan.md": "30ce488721458aa9c120c232f8ae4c32c94c2baeff1a5f6c6abf9f9be666a4d3",
}


def protocol():
    d = parent()
    for p in (QK, QH, QJ):
        for name, h in read("evaluated", p)["files"].items():
            if (
                name.endswith(".py")
                or name.startswith(("hourly-", "errors-"))
                or name == "choice.json"
            ):
                assert digest(p / name) == h
                d["dependencies"][str((p / name).relative_to(ROOT))] = h
        d["dependencies"][str((p / "evaluated.json").relative_to(ROOT))] = digest(
            p / "evaluated.json"
        )
    return d | {"host_plans": PLANS, "years": list(YEARS)}


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, obj):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(obj, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    save(
        k,
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            **protocol(),
        },
    )


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "pre":
        seal("pre")
    elif mode == "choose":
        check("pre")
        seal("chosen")
    elif mode == "end":
        check("chosen")
        seal("evaluated")
    elif mode == "check":
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
