"""Sample within the correct branch. Keep the original observation for comparison."""

import json
import sys

import numpy as np
from warm import qd

from common_west import EMM, HERE, frozen, restart, series, water_check


def stations(g, obs):
    j = next(i for i, p in enumerate(obs) if p[0] == EMM)
    _, k, old = obs[j]
    m = json.loads((HERE / "locations.json").read_bytes())["495"]
    L = g.net.length[k]
    assert g.channel_ids[k] == 495 and old == L
    assert g.node_ids[g.net.up[k]] == m["up"] and g.node_ids[g.net.down[k]] == m["down"]
    x = L * m["from_up"] / m["axis_length"]
    dx = L / g.net.n[k]
    left = (np.floor(x / dx - 0.5) + 0.5) * dx
    assert 0 < left <= x <= left + dx < L
    return j, [
        (key, k, v)
        for key, v in zip(
            ("arm", "lower_x", "higher_x"), (x, left, left + dx), strict=True
        )
    ]


def run(case):
    st, proof = frozen(case)
    w, src, g, issue, last, tr, clock, *_ = st
    obs = restart(case, st)
    j, extra = stations(g, obs)
    minimum = float("inf")

    def check(i, q, *_):
        nonlocal minimum
        for v in [q.c, q.cp, q.cn]:
            assert np.isfinite(v).all()
            minimum = min(minimum, float(v.min()))

    check(issue, tr)
    rr, y, _, b = qd.run(
        w, src, g, issue, last, obs + extra, every=3, start=tr, tally=check
    )
    old = series(case, "prior")[1]
    np.testing.assert_array_equal(clock[rr], old["t"])
    np.testing.assert_allclose(y[:, :43], old["y"], rtol=0, atol=1e-5)
    residual = abs(b["unaccounted"]) / b["mass_start"]
    assert residual < 1e-6 and minimum >= 0 and np.isfinite(y).all()
    water_check(w, proof)
    np.savez_compressed(
        HERE / (case + "-arm.npz"),
        t=clock[rr],
        samples=y[:, 43:],
        old=y[:, j],
        index=j,
        distances=[p[2] for p in extra],
        minimum=minimum,
        residual=residual,
    )
    print(case, "arm", residual, extra[0][2])


if __name__ == "__main__":
    run(sys.argv[1])
