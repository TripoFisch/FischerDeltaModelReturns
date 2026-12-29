"""Alternative operator locations on the same Dutch Slough forecast."""

import sys, json
import numpy as np
import replay_tide as rt
from sherman import SCR, HERE, save
from meter_ec import digest
from region_review import read


def profiles(case):
    from unittest.mock import patch
    import research_start

    with patch.object(rt, "initialize", research_start.initialize):
        st, proof, obs, _ = rt.start(case)
    w, src, g, i, last, tr, clock = st[:7]
    which = next(
        j for j, v in enumerate(obs) if v[0] == "Dutch Slough at Jersey Island"
    )
    name, j, x = obs[which]
    assert g.channel_ids[j] == 274
    sites = json.loads((HERE / "dutch-paths.json").read_text())["sites"]
    frac = {k: v["fraction"] for k, v in sites.items()}
    frac.update(upstream=0.0, junction223=1.0)
    L = g.net.length[j]
    assert abs(x - frac["model"] * L) < 1e-6
    more = obs + [(k, j, x if k == "model" else f * L) for k, f in frac.items()]
    low = float("inf")

    def observe(step, obj, *_):
        nonlocal low
        for z in (obj.c, obj.cn, obj.cp):
            assert np.isfinite(z).all()
            low = min(low, float(z.min()))

    rr, y, _, b = rt.qd.run(w, src, g, i, last, more, every=3, start=tr, tally=observe)
    y0, yc = y[:, : len(obs)], y[:, len(obs) :]
    record = rt.validate(case, st, proof, rr, y0, b, low)
    with read(case, "prior") as data:
        np.testing.assert_array_equal(y0, data["y"])
        np.testing.assert_array_equal(clock[rr], data["t"])
    np.testing.assert_array_equal(yc[:, 0], y0[:, which])
    t = clock[rr]
    flow = np.array(
        [
            np.interp(
                t, clock[i + 1 :] - 150, w.flow[i + 1 :, j] @ np.array([1 - f, f])
            )
            for f in frac.values()
        ]
    ).T
    assert np.isfinite(flow).all() and np.isfinite(yc).all()
    record.update(flow=digest(flow), ec=digest(yc), sites=frac, original=which)
    np.savez_compressed(
        SCR / (case + "-dutch-prof.npz"), t=t, q=flow, ec=yc, names=list(frac)
    )
    save(case + "-dutch-prof.json", record)
    print(case, record["residual"], np.max(abs(yc[:, 0] - yc[:, 2])))


if __name__ == "__main__":
    from coupled import HIST
    from contextlib import chdir

    with chdir(HIST / sys.argv[1]):
        profiles(sys.argv[1])
