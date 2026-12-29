"""Verify source identities and reuse only the frozen 2023 weather fit."""

import json
import sys
from pathlib import Path

from rr_source import digest
from rr_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RR = HERE.parent / "bay_riffle_reach_20261229"
OF = HERE.parent / "bay_feather_outlets_20261229"
PLANS = {
    "alerts-plan.md": "b51a1213646b53b096788c710788f6dc910eca079d467b0157f051f18e557d46",
    "calendar-plan.md": "0b0f7306f5fd773e775de6428073fb908b9543d08a1b73d9be4ad0dd4414c2e1",
    "choice-plan.md": "1e177a9157d5146e638b2b722a1841c3f1840bca30d02e86c388aa02bf71de28",
    "feedback-plan.md": "38f3d11a6b133705d23a98a5ed5a35b4c1aeb0f206f5ff36cf9171c862022d68",
    "ramp-plan.md": "ed3d2d54e8054e3f1c5de5bdb7b2a55260d8458d38ef42e56c829e16b3151bef",
    "release-plan.md": "a81ca1a56c59b84c9dff79c969f226a0defe2a5555a0be027f4ea9753377347b",
    "river-plan.md": "9d7f3b630b0c101982d376d6052c74e7feb83ee36912753d77f8ae4857cc867d",
    "timing-plan.md": "c1840e6d937ea7dc5d8f4b4ac172d2749da6d12762e97d7182e3a326325d9109",
}


def protocol():
    d = parent()
    deps = d["dependencies"]
    receipt = read("evaluated", RR)
    for name, h in receipt["files"].items():
        if name.endswith(".py") or name in (
            "forecast.json",
            "temperature-2024.json",
            "temperature-2026.json",
        ):
            assert digest(RR / name) == h, name
            deps[str((RR / name).relative_to(ROOT))] = h
    for p in (RR / "evaluated.json", OF / "identity.json"):
        deps[str(p.relative_to(ROOT))] = digest(p)
    site = read("identity", OF)["stations"]["ORF"]
    assert site["name"] == "OROVILLE FISH HATCHERY"
    assert ["TEMPERATURE, WATER, DEG F", "25", "(event)"] in [
        s[:3] for s in site["sensors"]
    ]
    return d | {"dependencies": deps, "host_plans": PLANS}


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
