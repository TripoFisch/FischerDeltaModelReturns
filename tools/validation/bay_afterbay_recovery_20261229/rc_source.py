"""Use the conserved heat comparison's fixed dates and source receipts."""

import json
import sys
from pathlib import Path

from bl_source import digest
from bl_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BL = HERE.parent / "bay_afterbay_turnover_20261229"
PLANS = {
    "fish-plan.md": "5e61c606f73f28eee5e4936be41124d45ed375a4643739c391a44fc93dd85e91",
    "kernel-plan.md": "735c73fd41af0d223655569b2320fbf37f76b4307702665e454118f0b68e1c31",
    "plug-plan.md": "9eb9f717ebae6956b246b0436a5fccbbbb0aa6855218464d929fafcba3e66a23",
    "recovery-plan.md": "9f48200324b78bbc7acdff5fa471bacdf0a9f9b0ed30dbc0cecab3f5469b0ca2",
    "shape-plan.md": "7b05a4abde15e25ad9e5bb044313427779f0d5db59811f6c0caa6c7e81a7a4f9",
    "stability-plan.md": "94158bf4fe4c5f7b85740f45770174decec482deb4ef6b0f2d8298bc973209d2",
    "supply-plan.md": "692531e41e431e139d67f259ede72dd04cefb30760e6685c8be32afa8e4ce0fb",
}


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


def protocol():
    prior = parent()
    deps = prior["dependencies"]
    doc = read("evaluated", BL)
    for name, h in doc["files"].items():
        if name.endswith(".py") or name.startswith("scores-"):
            assert digest(BL / name) == h, name
            deps[str((BL / name).relative_to(ROOT))] = h
    deps[str((BL / "evaluated.json").relative_to(ROOT))] = digest(BL / "evaluated.json")
    return prior | {"dependencies": deps, "host_plans": PLANS}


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
