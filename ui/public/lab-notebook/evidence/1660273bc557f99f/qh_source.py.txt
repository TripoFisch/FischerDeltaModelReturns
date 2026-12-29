"""Check dated weather and the historical temperature replay before transfer."""

import json
import sys
from pathlib import Path

from rx_source import digest
from rx_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RX = HERE.parent / "bay_riffle_target_20261229"
YEARS = (2023, 2024, 2026)
PLANS = {
    "chronology-plan.md": "1c5d4c3783be429e2f7398086994143e59b1b2e1734e52e2d57c8c606a29b385",
    "cloud-plan.md": "b747eefeb738ecb9662c130dd437834fcf4e48644b3e983945e9d14ad0ee20e0",
    "duration-plan.md": "7fc9ea206833258ab71a754a7ec8a92c9efd99aef4d76884cd111c493e2c9e2f",
    "origin-plan.md": "45f83d70d1701b789fd057cbe6ec59c64ef69b016dd1d500a07d5366112914d2",
    "parcel-plan.md": "2d58a3659cdb1d50f8bd39527216562b71ea4175a8903699289c5012a2bf1c51",
    "probability-plan.md": "aeb1b52f99dda558cb09af8c864c1d5344aee88f2116fd6fa452214bdf51a5cc",
    "support-plan.md": "20232c2452903a5fc9fb133cf58b5d56dcb555ec4e96ca59da00a3b4ebba7890",
}


def protocol():
    d = parent()
    for name, h in read("evaluated", RX)["files"].items():
        if (
            name.endswith(".py")
            or name == "choice.json"
            or name.startswith(("alerts-", "river-"))
        ):
            assert digest(RX / name) == h, name
            d["dependencies"][str((RX / name).relative_to(ROOT))] = h
    d["dependencies"][str((RX / "evaluated.json").relative_to(ROOT))] = digest(
        RX / "evaluated.json"
    )
    assert d["years"] == list(YEARS)
    return d | {"host_plans": PLANS}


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
