"""Reuse the frozen pulse temperature path and its matched historical observations."""

import json
import sys
from pathlib import Path

import numpy as np
from cp_model import replay
from cp_source import digest
from cp_source import protocol as parent
from forcing_source import launch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CP = HERE.parent / "bay_pulse_seasons_20261229"
PLANS = {
    "alarm-plan.md": "2e3396aee59ff58359c612058060b7cbbd2496437d6b75e8da21e4c756b529b9",
    "analog-plan.md": "df8792290d60c25804c0dbcc49d3d430af94b80cd9bcd321bd8e0684c1394df3",
    "exposure-plan.md": "dba0376b49fc0885cbb792f9bc20fcf22ec136c3e075cce4ee85de3a7b9bcee4",
    "rapid-plan.md": "54142bff1bd2c40aa81ed72fbaf63b455592b56310e6f26c1ef1b2a2a94c0a34",
    "reliability-plan.md": "6eb836d5fd6c674ca533b84beaf7dde3af616dd3be307ca7298c1710b6118730",
    "scale-plan.md": "029ffbd4cb17ea7a182743a3aa6839939ebd31b9acfc4c8bc4eecdcd0ee98659",
    "timing-plan.md": "70a4e43aaa094f258a4b9d8cb147efc849d39d7146b5b73ddfb9128dbf5c8197",
    "turnover-plan.md": "b0ceca4279b5d9731642cf60f94fa55711061eaeb31fb3223184833a9d032d81",
}
YEARS = (2023, 2024, 2026)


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
    names = (
        "cp_source.py",
        "cp_fit.py",
        "cp_model.py",
        "cp_intervals.py",
        "cp_event.py",
        "response.json",
        "evaluated.json",
    )
    for name in (*names, *(f"limits-{y}.json" for y in YEARS)):
        p = CP / name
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


def source(y):
    assert y in YEARS
    issue, target, truth, _, models = replay(y, "main")
    raw = launch(y, "summer", "main")[0]
    indices = np.searchsorted(raw["time"], issue)
    np.testing.assert_array_equal(raw["time"][indices], issue)
    return {
        "issue": issue,
        "target": target,
        "past": raw["history"][indices, :8, :-1],
        "air": raw["met"][indices].mean(-1),
        "truth": truth,
        "control": models["base"],
        "mean": models["pulse"],
    }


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
