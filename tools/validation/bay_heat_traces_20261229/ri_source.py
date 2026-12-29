"""Read-only sources. Predictors use prior-only daily history from the latest start."""

import json
import sys
from pathlib import Path

import numpy as np
from lb_data import YEARS, digest, signals
from lb_data import protocol as inherited
from mt_data import prepare
from prepare_spawn import SITES

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LB = HERE.parent / "bay_bounded_heat_20261229"
PLANS = {
    "age-plan.md": "85f769623c0c4b6eaef66000e28f7831811581e4442dbe8bfea8f54d71c33379",
    "alerts-plan.md": "00a8510d1bcfd59be9ebe27c4497da46f56f955d6b0b627c1239c63906941a9e",
    "choice-plan.md": "656582935333c029097141c3a028b334c57ef8be75abc2c67809400840a3bad4",
    "clock-plan.md": "c718ed0b1816a693b917b61a878c4162a0ebd4ccab4ab3d99c562f2c8b007b8d",
    "exchange-plan.md": "428d4516723bd4110002383f44374268b361c8a43ef8b374006301cd4abad260",
    "local-plan.md": "7a85db78062fabe7000a0b07f2bfbbf048ae12318a385c52e4bb8d4f1a5dc7f6",
    "source-plan.md": "a60abd54beaa001179fedc9a24c8c24388487640a237328daf1edc4e24c1d9e4",
    "transfer-plan.md": "81cb048cc7cb1f0f939aa799fd388ca307b6bbe9b09be349a0445fc7a5c09bdd",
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
    previous = inherited()
    files = previous["dependencies"]
    for name in ("lb_data.py", "lb_score.py", "lb_limits.py", "evaluated.json"):
        p = LB / name
        files[p.relative_to(ROOT).as_posix()] = digest(p)
    for y in YEARS:
        p = LB / f"scores-{y}.json"
        files[p.relative_to(ROOT).as_posix()] = digest(p)
    return {"host_plans": PLANS, "dependencies": files, "inputs": previous["inputs"]}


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


def sample(y):
    assert y in YEARS
    t, d, _, _, x, p = signals(y)
    second, z, check_p = prepare(y)
    for k in ("time", "history", "raw", "hourly", "riffle"):
        np.testing.assert_array_equal(second[k], x[k])
    base = p["t_branch_blend"]
    np.testing.assert_array_equal(check_p["t_branch_blend"], base)
    assert list(SITES) == [
        "KWK25",
        "CCR25",
        "BSF25",
        "BND25",
        "RDB25",
        "FTA25",
        "FOW25",
        "GRL25",
        "FRA25",
    ]
    history = np.concatenate([x["history"][:, :8], x["riffle"][:, None]], axis=1)
    last = np.column_stack([x["raw"][:, :8], x["latest"]])
    index = np.searchsorted(t, x["time"])
    np.testing.assert_array_equal(t[index], x["time"])
    truth = z["temp"]
    assert all(v.shape == (39, 9, 14) for v in (history, truth, base))
    assert np.all(np.diff(t) == 86400)
    assert np.all(np.diff(index) > 0)
    return (index, history, base, last), (truth, z["clean"], t, d, x, p)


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
