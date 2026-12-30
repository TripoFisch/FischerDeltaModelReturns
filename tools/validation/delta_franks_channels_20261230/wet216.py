"""Insert wet junction bearings into the independent substep sediment test."""

import json
import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import momentum216
import node
import numpy as np
from connection import ARMS, ROOT
from paths import run
from replay import DATES


def directions(study):
    tests = {}
    for key, r in study["masks"]["mapped"]["tests"].items():
        cost, minimum, anchor = key.split("-")
        if minimum != "1" or "problem" in r:
            continue
        records = [r["arms"][n] for n in ARMS]
        if any(v["touches_edge"] or v["at_200"] is None for v in records):
            continue
        for length in (100, 200) if anchor == "end" else (100,):
            axis = np.array([v[f"at_{length}"] for v in records] + [[0.0, 0.0]])
            np.testing.assert_allclose(np.linalg.norm(axis[:3], axis=1), 1.0)
            tests[f"{cost}_{anchor}_{length}"] = np.clip(-axis @ axis.T, -1.0, 1.0)
    return tests


ANGLES = directions(json.loads((ROOT / "tree.json").read_bytes()))
CASES = ("identity", *ANGLES)


def simulate(w, folder, day):
    if day not in DATES:
        raise ValueError("Unsupported day")
    unique = {}
    for name in CASES:
        dest = folder / name
        dest.mkdir(exist_ok=True)
        print(name, flush=True)
        if name == "identity":
            momentum216.replay(w, folder, day, [name])
            continue

        # Use unchanged hydraulic areas. The only difference is the approach vectors.
        def params(mode, profiles, cs=ANGLES[name]):
            assert mode == "hydraulic"
            return cs, None

        # Identical bearings give identical equations at fixed water.
        key = ANGLES[name].tobytes()
        prior = unique.get(key)
        if prior is None:
            with (
                patch.object(momentum216, "parameters", params),
                patch.object(
                    node, "observe", partial(momentum216.observe, mode="hydraulic")
                ),
            ):
                run(w, dest, day, [7], unaltered=False)
            unique[key] = name
        else:
            for suffix in ("-7.json", "-7.npz", "-node.npz"):
                (dest / (day + suffix)).write_bytes(
                    (folder / prior / (day + suffix)).read_bytes()
                )
        log = dest / (day + "-routes.json")
        record = json.loads(
            (log if prior is None else folder / prior / log.name).read_bytes()
        )
        assert record["case"] == (prior or "hydraulic")
        record["identical_to"] = prior
        np.testing.assert_array_equal(record["alignment"], ANGLES[name])
        record["case"] = name
        log.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    simulate(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
