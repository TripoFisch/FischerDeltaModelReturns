"""Exact observed times. Read verification only after running transport."""

import hashlib
import json
from pathlib import Path

import numpy as np

from ledger import HERE

TRUTH = {
    "sep03": "1da7e717d16b8449e30706ef6f7c4811ec9a527389bca2021ba69273d7c145b5",
    "oct03": "4c105883acbb75769ea1e2b556574fe246c2f11161da67b8f3e439033e0fa815",
    "nov02": "119e19822a2f97772cb105770900cce3349eb3673a816090192ef4886f453e94",
    "nov19": "666b394188ed4470c9ca5daf4627a1fb10a2734b88cc1e7326c64c44b9bfb02d",
}


def record(case, obs, given, held, t, issue):
    from exchange import GAUGES
    from extract import pair_guide

    path = Path(case + "-truth.npz")
    if case in TRUTH:
        digest = TRUTH[case]
    else:
        digest = json.loads((HERE / (case + "-inputs.json")).read_bytes())["truth"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    observations, holds = [], []
    with np.load(path) as f:
        for site in obs:
            i = [s[1:] for s in given + held].index(site[1:])
            actual, options = pair_guide(f["time"], f["values"][:, i], issue, t)
            observations.append(actual)
            holds.append(options[0])
    actual = np.column_stack(observations)
    names = np.array([o[0] for o in obs])
    assert len(set(names)) == len(obs) == 43
    if case in TRUTH:
        with (
            np.load(GAUGES / (case + "-river.npz")) as prior,
            np.load(GAUGES / (case + "-arrival.npz")) as hol,
        ):
            np.testing.assert_array_equal(prior["t"], t)
            np.testing.assert_array_equal(prior["actual"], actual[:, :10])
            np.testing.assert_array_equal(hol["hol"], actual[:, 10])
            np.testing.assert_array_equal(prior["baselines"][:, 0], holds[:10])
            np.testing.assert_array_equal(hol["options"][0], holds[10])
    np.savez_compressed(
        HERE / (case + "-observed.npz"), names=names, actual=actual, hold=holds, t=t
    )
