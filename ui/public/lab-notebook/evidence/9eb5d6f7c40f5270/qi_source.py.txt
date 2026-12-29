"""Public gauge archives, four prior site records and the planned steps."""

import json
import os
import sys
from pathlib import Path

from pw_source import queries
from qh_source import digest
from qh_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
POOL = Path(os.environ["PWRAW"])
SETS = ("summer-2024", "fall-2024", "summer-2026", "fall-2026")
PLANS = {
    "alternatives-plan.md": "56b9a58f4d9d204c33e1a9a85ecbb43912a9e5b835537b74ce1cd580ab853a97",
    "identity-plan.md": "4a2eae300aa6735b80989b6db53de7c63fadc0b17fc58b17708f79760f2573be",
    "lag-plan.md": "ba128bf2e34fd8b3422ef40c23dc45aa780b51a551c1f169b88f2f39f4920203",
    "pulse-plan.md": "b9262468baf6e9de8de3f1d52443a98636d31370ad2641089969da7802ed000b",
    "quality-plan.md": "1054c378d927fda20120b3607704eb40cb48d357a5a84973e8ca7c93364002c8",
    "screen-plan.md": "ed0b9d28963d89776f4b2740e77c75717d729bb6df8a2d61949e495b6025db37",
}


def protocol():
    d = parent()
    pw = HERE.parent / "bay_pool_waves_20261229"
    f = HERE.parent / "bay_feather_outlets_20261229"
    for p in (
        pw / "pw_source.py",
        HERE.parent / "bay_riffle_hours_20261229" / "qh_source.py",
        f / "support-2024.json",
        f / "support-2026.json",
        f / "identity.json",
    ):
        d["dependencies"][str(p.relative_to(ROOT))] = digest(p)
    for k, url in queries().items():
        p = POOL / (k + ".bin")
        info = json.loads(p.with_suffix(".receipt").read_bytes())
        assert info["url"] == url and info["sha256"] == digest(p)
        for q in (p, p.with_suffix(".receipt")):
            d["inputs"]["PWRAW/" + q.name] = digest(q)
    d.pop("years")
    return d | {"sets": list(SETS), "host_plans": PLANS}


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
