"""Run candidate arms in isolated processes with one immutable cache per start."""

import json
import sys
from pathlib import Path

import numpy as np

from cold import load_seed, qd
from common_west import HERE, frozen, restart, series, water_check


def run(pkg, case, arm):
    st, proof = frozen(case)
    log = {"arm": arm, "case": case}
    cold = arm in {"graph", "flat"}
    if cold:
        st, log["warm"] = load_seed(case, pkg, st, arm)
    w, src, g, issue, last, tr, clock, *_ = st
    if cold:
        obs = restart(case, st, exact=False)
    else:
        from dutch import routes

        joint = arm in ("paired", "bounded", "edge")
        obs, log["dutch"] = routes(case, st, "both" if joint else arm)
        if joint:
            from arm import stations

            j, append = stations(g, obs)
            obs.extend(append[:1])
            if arm != "paired":
                from envelope import apply

                log["pool"] = apply(st, arm)
    minimum = float("inf")

    def check(i, q, *_):
        nonlocal minimum
        for v in [q.c, q.cp, q.cn]:
            assert np.isfinite(v).all()
            minimum = min(minimum, float(v.min()))

    check(issue, tr)
    rr, y, _, budget = qd.run(
        w, src, g, issue, last, obs, every=3, start=tr, tally=check
    )
    residual = abs(budget["unaccounted"]) / budget["mass_start"]
    assert residual < 1e-6 and minimum >= 0 and np.isfinite(y).all()
    water_check(w, proof)
    previous = series(case, "prior")[1]
    np.testing.assert_array_equal(clock[rr], previous["t"])
    log.update(residual=residual, minimum=minimum, budget=budget)
    if log.get("warm", {}).get("skip"):
        np.testing.assert_allclose(y, previous["y"], atol=1e-5, rtol=0)
    if not cold and joint:
        if arm == "paired":
            with np.load(HERE / (case + "-both.npz")) as original:
                log["maximum"] = float(np.max(np.abs(y[:, :43] - original["y"])))
                assert log["maximum"] < 1e-5
        y[:, j] = y[:, 43]
        y = y[:, :43]
    dest = HERE / (case + "-" + arm + ".npz")
    np.savez_compressed(dest, t=clock[rr], y=y)
    dest.with_suffix(".json").write_text(
        json.dumps(log, indent=2, allow_nan=False, default=lambda a: a.item()) + "\n"
    )
    print(
        case,
        arm,
        residual,
        len(log.get("warm", {}).get("gauges", [])),
        np.max(np.abs(y - previous["y"])),
    )


if __name__ == "__main__":
    for arm in sys.argv[3:]:
        run(Path(sys.argv[1]), sys.argv[2], arm)
