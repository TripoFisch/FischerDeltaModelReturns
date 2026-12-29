"""No downloads. Source data are the previously checked historical records."""

import json
import os
import sys
from pathlib import Path

import qs_lineage
import qs_source
from mt_data import prepare
from qs_assemble import shape
from qs_source import digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
QS = HERE.parent / "bay_sensor_pulses_20261229"
TG = HERE.parent / "bay_thermal_gaps_20261229"
YEARS = (2023, 2024, 2026)
PLANS = {
    "clocks-plan.md": "6d76ebf570cb4503a2cb1fa63a79e97db637a6d12b119fb52d377dfdacd3388b",
    "deficit-plan.md": "9d379090120d538c132567b3e27874d2affeccbb51d2dcad9f5b8c24b40194ca",
    "forecasts-plan.md": "96908f1b95b92b5e5e27cf099ac6cfa585547fb9aa09118cf24a8907c05308b0",
    "limit-plan.md": "bc2f3940e5d9e259bd21d93d1f22c04018302f9e40e94ed00994f24c163a86a4",
    "matrix-plan.md": "e4d7498e3e9fb4e8be6915306f4bae75c70cbeb02f797148a49a956b1216bf98",
    "shared-plan.md": "a0e773798f4f56826cbe4d1edfa9befe26c87b8d717cfe8d5a37fc71eee06b6c",
}
qs_source.CACHE = qs_lineage.CACHE = Path(os.environ["QSRAW"])


def read(k, root=HERE):
    return json.loads((root / (k + ".json")).read_bytes())


def save(k, data):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(data, indent=1, default=lambda a: a.tolist(), allow_nan=False) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def protocol():
    previous = read("evaluated", QS)
    inputs = {}
    for name, h in previous["inputs"].items():
        k, f = name.split("/")
        assert Path(f).name == f and ".." not in f
        if k == "SCR":
            k = "QSRAW"
        assert digest(Path(os.environ[k]) / f) == h
        inputs[k + "/" + f] = h
    deps = previous["dependencies"]
    files = [
        QS / k
        for k in (
            "evaluated.json",
            "qs_source.py",
            "qs_lineage.py",
            "qs_assemble.py",
            "chosen.json",
        )
    ]
    files.extend(TG / f"weeks-{y}.json" for y in YEARS)
    deps.update({p.relative_to(ROOT).as_posix(): digest(p) for p in files})
    for name, h in deps.items():
        assert digest(ROOT / name) == h
    return {"host_plans": PLANS, "dependencies": deps, "inputs": inputs}


def check():
    p = read("pre")
    assert p == p | protocol()
    for name, h in p["files"].items():
        assert digest(HERE / name) == h


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    save(k, {"files": files, **protocol()})


def signals(y):
    assert y in YEARS
    t, _, event, _, status, accepted, _ = qs_lineage.assemble(y)
    assert accepted[5] and accepted[7]
    x, _, p = prepare(y)
    return t, shape(event[:-4]), shape(event[4:]), shape(status[:-4] == "flagged"), x, p


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        seal("pre")
    elif sys.argv[1:] == ["end"]:
        check()
        seal("evaluated")
    elif sys.argv[1:] == ["check"]:
        check()
    else:
        raise ValueError("pre, check or end")
