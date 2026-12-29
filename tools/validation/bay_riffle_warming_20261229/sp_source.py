"""Apply the earlier frozen selection without fitting another season."""

import json
import sys
from pathlib import Path

from rz_source import digest
from rz_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RZ = HERE.parent / "bay_riffle_downstream_20261229"
PLANS = {
    "branches-plan.md": "b9d02d0279797f9675943d0abe69c0f25112e776207bb1bd4a734b1da47f1265",
    "exposure-plan.md": "d8767084fa660c9a50981e5d215ba31d3a76912f2b0dd1d6053d86bb94ecd637",
    "limits-plan.md": "bcd5b37fc0be4f5f18fabed3190ac945831bbd06b88d1fedc9139c8579228789",
    "pulse-plan.md": "d7bf652e5b52b05d3d878a0e1c456d4972a72a4d749b752c337170a0cdc2d23c",
    "schedule-plan.md": "f3b1c75c9046f526bca3a10ef92831edcf7287a167ac4745f0dfa8ca75f7af0e",
    "source-plan.md": "8f191b124e05ae3acee3409b3f78f2d21f11ae366df1785cd8c147dcad4596a9",
    "transfer-plan.md": "d56c4002ef202be7dd6d5c522818359c15d51eaa524118b1cf9aa49f2b78d536",
}


def protocol():
    scope = parent()
    for name, h in read("evaluated", RZ)["files"].items():
        if name.endswith(".py") or name == "choice.json":
            assert digest(RZ / name) == h
            scope["dependencies"][str((RZ / name).relative_to(ROOT))] = h
    assert read("choice", RZ)["selected"] == "step_one"
    scope["dependencies"][str((RZ / "evaluated.json").relative_to(ROOT))] = digest(
        RZ / "evaluated.json"
    )
    return scope | {"host_plans": PLANS}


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
