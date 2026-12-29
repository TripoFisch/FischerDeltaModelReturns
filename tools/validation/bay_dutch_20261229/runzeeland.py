"""Reproduce the component control before computing any alternate apertures."""

import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np

from barrier import CASES
from zeedata import CALENDAR, LAB, PRIOR, TARGETS, read, save, sources
from zeenetwork import inventory, run
from zeescore import assess, check_baseline


def commit(period, step, name, sim):
    folder = LAB.parent / "private"
    folder.mkdir(exist_ok=True)
    np.savez_compressed(
        folder / f"{period}-{step}-{name}.npz",
        times=sim["times"],
        discharge=sim["q"],
        closed=sim["closed"],
        interior=np.stack([sim["stages"][site] for site in TARGETS]),
    )


def suite(group, experiments):
    prior = json.loads(PRIOR.read_bytes())
    base = group == "control"
    if base:
        save(
            "replay-inputs",
            {
                "input_ids": sources(),
                "network": inventory(),
                "measurements": {p: read(p)[1] for p in ("ordinary", "pia")},
            },
        )
    else:
        assert Path("control-complete.json").exists()
    log = {}
    for period in CALENDAR:
        streams, _ = read(period)
        for step in (300, 150):
            data = {}
            for name, (opening, mutate) in experiments.items():
                sim = run(period, streams, step, opening, mutate)
                result = assess(period, streams, sim)
                commit(period, step, name, sim)
                result["hydraulics"] = sim["info"]
                if opening:
                    result["opening"] = asdict(opening)
                if name == "current":
                    assert base
                    data["exterior"] = assess(period, streams, sim, external=True)
                data[name] = result
                stats = result["mean_rmse"]
                print(
                    period,
                    step,
                    name,
                    round(stats["paired"], 5),
                    round(stats["both_00"], 5),
                    "closed",
                    sim["info"]["closed_steps"],
                    flush=True,
                )
                if step == 300 and name == "current":
                    check_baseline(period, result, sim["info"], prior)
            key = f"{group}-{period}-{step}"
            save(key, data)
            log[key] = list(data)
    save(group + "-complete", log)


if __name__ == "__main__":
    phase = sys.argv[1]
    assert phase in ("control", "barriers")
    suite(
        phase,
        {
            k: (v, None)
            for k, v in CASES.items()
            if (k == "current") == (phase == "control")
        },
    )
