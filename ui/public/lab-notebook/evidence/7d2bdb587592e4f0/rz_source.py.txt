"""Earlier reservoir and inlet archives with fixed launch dates."""

import json
import sys
from pathlib import Path

from rc_source import digest
from rc_source import protocol as earlier
from rx_source import protocol as upstream

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RC = HERE.parent / "bay_afterbay_recovery_20261229"
RX = HERE.parent / "bay_riffle_target_20261229"
PLANS = {
    "clocks-plan.md": "fe841a0f579f66ea6422661f90c8243f496540d8e26268fea8ab3e33aa40e70e",
    "continuity-plan.md": "ca3ffc212e512abbeaf2870495f05805771b7b5910d0d32b4c4463b2899c4a43",
    "direct-plan.md": "7ad08bc1970b0d783a817d23f601c9730fe42c0d5c4be6c0ecc2ba424a5b332b",
    "ecology-plan.md": "cb5dfbc367d40c1ff3f795767925415cfe4fb68bd1dbe8e143e24845f01d0f22",
    "overlap-plan.md": "8d99f320c796a604597f817b360e434f7ea20ecc0f2836c02bd0e266cb1da715",
    "reservoir-plan.md": "9eb8f1c4e575d1e33a5c9402b812de3e30b65d412edac6a1e2023ffed3e6f12d",
    "transfer-plan.md": "d8a394e507a74790d7600672a45e95d72f430e156aa79ed59d865612d07f7ca4",
}


def protocol():
    a, b = earlier(), upstream()
    deps = a["dependencies"] | b["dependencies"]
    assert all(deps[k] == v for k, v in a["dependencies"].items())
    inputs = a["inputs"] | b["inputs"]
    assert all(inputs[k] == v for k, v in a["inputs"].items())
    for base in (RC, RX):
        d = read("evaluated", base)
        for name, h in d["files"].items():
            if name.endswith(".py"):
                assert digest(base / name) == h, name
                deps[str((base / name).relative_to(ROOT))] = h
        p = base / "evaluated.json"
        deps[str(p.relative_to(ROOT))] = digest(p)
    return {"inputs": inputs, "dependencies": deps, "host_plans": PLANS}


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
