"""Pinned sources for a separate hydrological response test."""

import json
import os
import sys
from pathlib import Path

from rx_source import digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QT = HERE.parent / "bay_riffle_control_20261229"
QI = HERE.parent / "bay_intake_wave_20261229"
RX = HERE.parent / "bay_riffle_target_20261229"
RS = HERE.parent / "bay_riffle_earlier_20261229"
YEARS = (2021, 2022, 2023, 2024, 2026)
PLANS = {
    "arrival-plan.md": "bbadd65752f0647e22caa18dc5f8abe28b30128e4140ebb6d877a3c50636d83b",
    "clock-plan.md": "3c8a1daeb9d639b165320df764c2f0614a41ed585a3b89d878aa7756eece9b4a",
    "exposure-plan.md": "63d22f31a63344128b4893c7538737e8c8947587baf07db71061cbf44994f090",
    "geometry-plan.md": "6ab57c7de3dae31aeaba22ee763bfea48089cd99a50fcd196a8f80c60ffdbd7c",
    "seasons-plan.md": "28771a45a9733831c1c72acd7525821bc3347815b1edc7d8540f43a35cc787be",
    "volume-plan.md": "cbde0f81cc6721adba83206f128650014d7b12560f50238a8af1afd80796b9d5",
}


def protocol():
    d = read("evaluated", QT)
    assert d["fall"] == list(YEARS)
    deps = d["dependencies"]
    for file, h in d["files"].items():
        if file.endswith(".py"):
            deps[str((QT / file).relative_to(ROOT))] = h
    for location, name in [
        (QT, "evaluated"),
        (QI, "sites-summer-2024"),
        (RX, "choice"),
        (RX, "river-2024"),
        (RX, "river-2026"),
        (RS, "points-2021"),
        (RS, "points-2022"),
    ]:
        p = location / (name + ".json")
        deps[str(p.relative_to(ROOT))] = digest(p)
    for key, h in deps.items():
        assert digest(ROOT / key) == h, key
    for key, h in d["inputs"].items():
        folder, filename = key.split("/")
        assert digest(Path(os.environ[folder]) / filename) == h, key
    return {"dependencies": deps, "inputs": d["inputs"], "host_plans": PLANS}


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
