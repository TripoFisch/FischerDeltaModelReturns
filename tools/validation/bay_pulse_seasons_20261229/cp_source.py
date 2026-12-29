"""Use only archival gauge and forecast files already retained by Sturgeon."""

import json
import sys
from pathlib import Path

from px_source import digest
from px_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PX = HERE.parent / "bay_heat_memory_20261229"
TS = HERE.parent / "bay_thermal_source_20261229"
HY = HERE.parent / "bay_hybrid_20261228"
BIO = HERE.parent / "bay_spawn_exposure_20261229"
PLANS = {
    "feather-plan.md": "7d528aaabdb001b31c92b705c5d03b3cc89c30af3d2cb8eb2207e9b9fc5f2500",
    "front-plan.md": "ca69520b3d99a55bfa58280fdfd1347dda265f5c079937dd21d4d7b6f3f6462c",
    "habitat-plan.md": "c1b310284cc52236ccf3bf03e0301a92a6abc8e4f45678557f05a52e59c20228",
    "interval-plan.md": "c596889a1a367328bf5161562bd89e77a57f252f79b1f89188816b8b2ce7e7a0",
    "replay-plan.md": "148fdef7d5353618b192ab12d6980d1827e669d5e8132e7324efd0f0d616f576",
    "sacramento-plan.md": "92f5cc21aed1d6840ccdd1475f686c220890e8a6e149876aa0044cc9c0aeb90e",
    "season-plan.md": "3b1b2f381ad3e73465d3d5d2d075936281227b508d81b3c733a7c1e64cadad3a",
    "stress-plan.md": "5b21414f32befd8ba96aa7e95391ace5d351455bce25367425d8fb7ac0590553",
}
YEARS = (2023, 2024, 2026)
FIT = (2021, 2022)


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
    z = parent()
    deps = z["dependencies"]
    for folder, names in (
        (
            PX,
            (
                "px_source.py",
                "px_methods.py",
                "px_fit.py",
                "calibration.json",
                "evaluated.json",
            ),
        ),
        (HY, ("air-history.json", "air-weights.json")),
        (BIO, ("predict_spawn.py", "choice.json")),
        (
            TS,
            (
                "source-fits.json",
                "dynamic_source.py",
                "fit_source.py",
                "clock_source.py",
                "dam_source.py",
                "state_source.py",
                "transport_source.py",
                "forcing_source.py",
                "collect_source.py",
                "source_hours.py",
            ),
        ),
    ):
        for name in names:
            p = folder / name
            deps[p.relative_to(ROOT).as_posix()] = digest(p)
    return {"dependencies": deps, "inputs": z["inputs"], "host_plans": PLANS}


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
    if sys.argv[1:] == ["pre"]:
        seal("pre")
    elif sys.argv[1:] == ["choose"]:
        check("pre")
        seal("chosen")
    elif sys.argv[1:] == ["end"]:
        check("chosen")
        seal("evaluated")
    elif sys.argv[1:] == ["check"]:
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
