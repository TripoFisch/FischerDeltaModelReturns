"""Inject only the forecast Martinez boundary. Keep the southern controls fixed."""
from __future__ import annotations

import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np

from initialized import HERE, sf
from grade import ARMS, predictions
from marine import save
import through


def replay(store, inputs, barrier, prior, root, arm):
    receipt = sf.read(HERE / "weather-lock.json")
    name = "nov19-9415102-ecmwf_ifs"
    weather = predictions(root/"lock", receipt, name)
    original = through.verify

    def supply(source, token, folder):
        sf.require(token == "nov19-9415102", "unchanged origin")
        old = original(source, token, prior/"sealed")
        np.testing.assert_allclose(weather["control"], old["control"], rtol=0, atol=1e-12)
        return dict(control=old["control"], **{arm: weather[arm]})

    with patch.object(through, "verify", supply):
        through.replay(store, inputs, barrier, root, arm)
    save(root / arm / "single-run.json",
         dict(trial=sf.digest(root / arm / "arm.json"), software=sf.digest(Path(__file__)),
              sealed=sf.digest(HERE/"weather-lock.json"), signal=receipt["issues"][name]))


def downstream(previous, stage, barrier, root):
    methods = {}
    for arm in ARMS:
        record = sf.read(root / arm / "single-run.json")
        sf.require(record["software"] == sf.digest(Path(__file__)) and
                   record["trial"] == sf.digest(root / arm / "arm.json") and
                   record["sealed"] == sf.digest(HERE/"weather-lock.json"), "verified trial")
        methods[arm] = record
    with patch.object(through, "ARMS", ARMS):
        through.downstream(previous, stage, barrier, root, root / "southern.json")
    save(root / "propagation.json", dict(sf.read(root / "southern.json"), intervention=methods))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=(*ARMS, "downstream"))
    for name in ("store", "inputs", "previous", "stage", "barrier", "prior", "root"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    if args.task == "downstream":
        downstream(args.previous, args.stage, args.barrier, args.root)
    else:
        replay(args.store, args.inputs, args.barrier, args.prior, args.root, args.task)
