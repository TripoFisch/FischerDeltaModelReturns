"""Regenerate the divided-step water from the retained solver and keep only changed rows."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "bay_tidal_flux_20261228"
sys.path.insert(0, str(BASE))
from fdmr_plugins.dsm2 import shadow_transport
from fdmr_plugins.transport import state
from replay import water_check
from warm import check, driver, load, qd


def receipt(case):
    return json.loads((BASE / (case + "-adaptive.json")).read_bytes())


def restored(case):
    setup = load(case)
    data = setup[0]
    with np.load(case + "-changes.npz", allow_pickle=False) as delta:
        for key in ("flow", "opening_flow", "qext"):
            getattr(data, key)[delta["indices"]] = delta[key]
    water_check(data, receipt(case))
    return setup


class Complete(Exception):
    pass


def run(base, case):
    proof = receipt(case)
    assert check(base) == proof["package"]
    info = json.loads((BASE / (case + "-river.json")).read_bytes())["warm"]
    setup = load(case)
    w, _, g, issue, _last, *_ = setup
    keys = ("flow", "opening_flow", "qext")
    rows = np.array(sorted(map(int, proof["durations"])), dtype=int)
    assert np.all(rows > issue)
    result = {"indices": rows}
    if not len(rows):
        for key in keys:
            result[key] = getattr(w, key)[rows]
    else:

        def receive(tidefile, first, net, run, e, points, sizes, *args, **kw):
            after = state.from_solver(net, run, e, points, sizes, qd.qext_pools(g))
            water_check(after, proof)
            for key in keys:
                result[key] = getattr(after, key)[rows]
            raise Complete

        sparse = case == "nov19"
        folder = "20261119T1200Z-asof" if sparse else "run"
        opts = (
            {}
            if sparse
            else {
                "origin": info["origin"],
                "end": info["end"],
                "warmup_days": 7,
                "conditional_observed_boundaries": True,
            }
        )
        with patch.object(shadow_transport, "prepare", receive):
            try:
                driver.run(
                    base / "region",
                    base / folder,
                    base / "gauges.sqlite",
                    "own",
                    21,
                    dsstool=base / "runtime/dsstool",
                    **opts,
                )
            except Complete:
                pass
            else:
                raise RuntimeError("missing expanded water")
    np.savez_compressed(case + "-changes.npz", **result)
    restored(case)
    assert check(base) == proof["package"]
    print(case, "changed rows", rows.tolist(), "all expanded water arrays match")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve(), sys.argv[2])
