"""Replay the independent research entry point on all six frozen water fields."""

import json
import sys

import numpy as np
from warm import qd

from common_west import HERE, HOL, frozen, stations, water_check, western
from west_start import initialize, sample_in_arm


def verify(case):
    st, proof = frozen(case)
    w, src, g, issue, last, tr, clock, given, held, history, values = st
    log = initialize(
        western.CFG,
        g,
        w,
        tr,
        issue,
        clock[issue - 300 : issue + 1],
        history,
        given,
        values,
    )
    obs = stations("river", case, g, given, held) + [
        next(x for x in given if x[0] == HOL)
    ]
    obs.extend(o for o in given if o[1:] not in [s[1:] for s in obs])
    obs = [sample_in_arm(g, s) for s in obs]
    low = float("inf")

    def check(i, q, *_):
        nonlocal low
        for v in [q.c, q.cp, q.cn]:
            assert np.isfinite(v).all()
            low = min(low, float(v.min()))

    check(issue, tr)
    rr, y, _, budget = qd.run(
        w, src, g, issue, last, obs, every=3, start=tr, tally=check
    )
    water_check(w, proof)
    residual = abs(budget["unaccounted"]) / budget["mass_start"]
    with np.load(HERE / (case + "-bounded.npz")) as f:
        np.testing.assert_array_equal(clock[rr], f["t"])
        err = float(np.max(np.abs(f["y"] - y)))
    assert err < 1e-5 and residual < 1e-6 and low >= 0
    log.update(max_difference=err, minimum=low, residual=residual, case=case)
    (HERE / (case + "-verified.json")).write_text(
        json.dumps(log, indent=2, allow_nan=False, default=lambda a: a.item()) + "\n"
    )
    print(case, err, residual, low)


if __name__ == "__main__":
    verify(sys.argv[1])
