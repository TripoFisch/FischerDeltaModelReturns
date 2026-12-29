"""Read only archived measurement and forecast inputs. Satellite never drives a prediction."""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import of_inputs
import of_sources
from prepare_spawn import average, times
from ri_source import YEARS, digest, sample
from ri_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RI = HERE.parent / "bay_heat_traces_20261229"
OF = HERE.parent / "bay_feather_outlets_20261229"
LT = HERE.parent / "bay_afterbay_surface_20261229"
RAW = Path(os.environ["OFRAW"])
PLANS = {
    "budget-plan.md": "1bb189436fe1a811eb6f635112fb2cb86b8adee863181a419181c18e457ef37f",
    "contrast-plan.md": "71b424f8fc47e781deccce531c32419f4dfbe9c466b60a7a0c04c0887bf67622",
    "evidence-plan.md": "a28b99326eff73de52a2ed4231f5b4878b63222ba75c5de66ab7ac60e84be39b",
    "exposure-plan.md": "6c380ad3dd1602d64d7ea24039a88cbd13369b7369c1912076bb0903fc4066ad",
    "reliability-plan.md": "725dcdfa760b65c2effc2af9a0f1d936a8f08549847cd50db8a360b1d9ba908e",
    "selection-plan.md": "2b5b49e038accdfc6043454566afc6b24de3fc37d8424d6f8d7936eddf7cb359",
    "serial-plan.md": "fa314b2644cd30bdd315bbbb593636f9b2337adadaddcc3859197beef446dc97",
    "timing-plan.md": "ae7c4691c9b6907bcedb43a6ba3da3e00102d010ac12ef412343454e8148cdc3",
    "vertical-plan.md": "60037a08615910c36a8c4585c4fd6e8c3a2169eb7e2b75fd9d3537316033da46",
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
    z = parent()
    deps = z["dependencies"]
    inputs = z["inputs"]
    sky = read("evaluated", LT)
    deps.update(sky["dependencies"])
    for f, h in sky["inputs"].items():
        if f.startswith("OFRAW/"):
            assert digest(RAW / f.split("/")[1]) == h
            inputs[f] = h
    for folder, names in (
        (
            RI,
            (
                "ri_source.py",
                "ri_methods.py",
                "ri_model.py",
                "ri_alert.py",
                "evaluated.json",
            ),
        ),
        (OF, ("of_sources.py", "of_models.py", "of_inputs.py", "evaluated.json")),
        (LT, ("evaluated.json", "surface.json", "gauges.json")),
    ):
        for name in names:
            path = folder / name
            deps[path.relative_to(ROOT).as_posix()] = digest(path)
    return {"dependencies": deps, "inputs": inputs, "host_plans": PLANS}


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


def source(y, case="main"):
    assert y in YEARS
    with patch.object(of_sources, "CACHE", RAW):
        f, truth = of_inputs.issue(y, case)
    t = times(y)
    with patch.object(of_sources.hp.collect_spawn, "CACHE", of_sources.hp.OBS):
        dates, values, _flags = of_inputs.prepare_spawn.records(
            y, "civil" if case == "civil" else "main"
        )
    slots = np.searchsorted(dates, t)
    np.testing.assert_array_equal(dates[slots], t)
    current = values[slots, 10]
    if case in ("embargo", "civil"):
        current[:, -1] = np.nan
    f["checked_total"] = average(current)
    f["issue"] = t
    if case == "main":
        packed, target = sample(y)
        np.testing.assert_array_equal(f["branch"], packed[2][:, 5:8])
        np.testing.assert_array_equal(truth["temp"], target[0])
        for i in range(len(t)):
            copied = values.copy()
            copied[slots[i] + 1 :] = np.nan
            np.testing.assert_array_equal(
                f["checked_total"][i], average(copied[slots[i], 10])
            )
    return f, truth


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
