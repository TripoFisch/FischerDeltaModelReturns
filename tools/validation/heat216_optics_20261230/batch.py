"""Isolated direct-transport launcher. Only the forecast surface exchange is mutable."""

import importlib
import json
import multiprocessing as mp
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from origin import KEYS, PULSE, cross, load
from paired import baseline, effect


def launch(task):
    day, study, mode, work, root, db, scratch = task
    change = importlib.import_module(study) if study != "control" else None
    dest = scratch / study / mode
    info = load(PULSE / "pulses.json")[day]["meta"]
    previous = cross.inputs
    note = {k: info[k] for k in ("issue", "water", "cycle", "driver_sha256")}
    created = []

    def configure(case, packet, name):
        source, start, air = previous(case, packet, name)
        _, water, cfg, _, g, w, section, clock = case
        issue = packet["issue"]
        at = int(np.searchsorted(clock, issue))
        assert (
            name == "C"
            and water == info["water"]
            and info["cycle"] < issue == info["issue"]
        )
        assert clock[at] == issue and g.dt == 300 and np.all(np.diff(clock) == g.dt)
        assert np.array_equal(air.future, clock > issue)
        assert np.array_equal(air.sun, air.other.sun)
        if change:
            air, finalize = change.prepare(air, cfg, g, w, section, clock, at, mode)
            created.append(finalize)
        return source, start, air

    with patch.object(cross, "inputs", configure):
        cross.run((day, ("C",), work, root, db, dest))
    if change:
        assert len(created) == 1
        note["effect"] = created[0]()
    path, a, meta = baseline(day, root)
    diff, receipt = effect(path, a, meta, dest)
    assert np.isfinite(diff).all()
    if not change:
        assert not np.any(diff), float(abs(diff).max())
    note["peak_response_C"] = float(abs(diff).max())
    note["array"] = receipt["hash"]
    (dest / (day + "-forcing.json")).write_text(
        json.dumps(note, allow_nan=False) + "\n"
    )
    print(day, study, mode, flush=True)


def run(study):
    root = Path(os.environ["X"])
    work = Path(os.environ["W"])
    db = Path(os.environ["REF"])
    out = Path(os.environ["U"])
    modes = (
        importlib.import_module(study).MODES if study != "control" else ("unchanged",)
    )
    for mode in modes:
        (out / study / mode).mkdir(exist_ok=True, parents=True)
    if study != "control":
        for d in KEYS:
            check = load(out / "control" / "unchanged" / (d + "-forcing.json"))
            assert check["peak_response_C"] == 0.0 and check["cycle"] < check["issue"]
    tasks = [(day, study, mode, work, root, db, out) for day in KEYS for mode in modes]
    with mp.get_context("spawn").Pool(3) as workers:
        list(workers.imap_unordered(launch, tasks, chunksize=1))


if __name__ == "__main__":
    run(sys.argv[1])
