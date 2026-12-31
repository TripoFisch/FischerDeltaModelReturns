"""Trace each November Martinez forecast into the six southern gauges."""
from __future__ import annotations

import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np

from marine import save
from hindcast_data import BARRIER, HERE, sf
from forward import ARMS
from skill import verify
import rerun
import judge


def replay(store, inputs, barrier, root, arm):
    source = sf.read(HERE / "predictions.json")
    values = verify(source, "nov19-9415102", root / "sealed")
    if arm not in values:
        raise ValueError("unsupported intervention")
    inherited = sf.read(BARRIER / "forcing-lock.json")["runs"]["nov19"]
    old = barrier / "clocks/nov19.npz"
    sf.require(inherited["sha256"] == sf.digest(old), "boundary source")
    with np.load(old) as f:
        data = dict(f)
    np.testing.assert_allclose(values["control"]/sf.FOOT, data["MRZ_dss"], rtol=0, atol=.0001)
    out = root / arm
    out.mkdir(exist_ok=False)

    def targets(folder, case):
        sf.require(case == "nov19" and folder == out, "one forecast")
        return inherited, data, values[arm]

    def tide(run, origin, candidate, issue, at):
        node, prior = run.stage[0]
        raw = np.asarray(prior, float)
        sf.require(len(run.stage) == 1 and len(candidate) * 3 == len(raw)-issue, "single boundary")
        np.testing.assert_allclose(raw[issue + 2::3] / sf.FOOT, origin["MRZ_hydro"], rtol=0, atol=1e-5)
        np.testing.assert_array_equal(at[issue + 2::3], origin["time"])
        # Signed assay values are already in metres. No observations after
        # issue enter this path. Keep the original step at the issue time.
        prediction = np.r_[raw[issue-1], candidate]
        actual = raw.copy()
        actual[issue:] = np.interp(at[issue:], at[issue-1::3], prediction)
        np.testing.assert_array_equal(actual[issue+2::3], candidate)
        run.stage[0] = (node, actual.tolist())
        return dict(start=int(at[issue]), steps=int(len(actual)-issue), actual=actual)

    # The earlier 'tide' entry point supplies the hydraulic checks. Replace
    # both access to later measurements and its sensitivity intervention.
    with patch.object(rerun, "targets", targets), patch.object(rerun, "restore_tide", tide):
        rerun.replay(store, inputs, out, "tide")
    receipt = sf.read(out / "replays/tide/record.json")
    save(out / "arm.json", dict(arm=arm, measurements_after_cutoff=False, inherited=receipt,
                                weather=sf.digest(HERE/"predictions.json"), code=sf.digest(Path(__file__))))


def downstream(previous, stage, barrier, root, output):
    _, _, field, panel, _ = judge.check_inputs("nov19", previous, stage, barrier)
    study = dict(arms={}, results={})
    for arm in ARMS:
        file = root / arm / "replays/tide/trial.npz"
        proof = sf.read(root / arm / "arm.json")
        sf.require(proof["arm"] == arm and proof["code"] == sf.digest(Path(__file__)) and
                   proof["weather"] == sf.digest(HERE/"predictions.json") and
                   proof["inherited"]["trial"] == sf.digest(file), "wrong arm")
        study["arms"][arm] = proof
        with np.load(file) as z:
            for site in (*judge.levels.GAUGES, "flow"):
                panel[site][arm] = z[site]
    for site in (*judge.levels.GAUGES, "flow"):
        group = {}
        for method, signal in panel[site].items():
            row = judge.metric("nov19", site, method, field[site], signal)
            if site != "flow":
                row["branches"] = judge.half_tide(field[site], signal)
            group[method] = row
        study["results"][site] = group
    save(output, study)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=(*ARMS, "downstream"))
    for name in ("store", "inputs", "previous", "stage", "barrier", "root"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    if args.task == "downstream":
        downstream(args.previous, args.stage, args.barrier, args.root, args.root / "downstream.json")
    else:
        replay(args.store, args.inputs, args.barrier, args.root, args.task)
