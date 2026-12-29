"""Reproduce the baseline and record both sides of the two approaches."""

from contextlib import chdir
from coupled import HIST
import seed_cloud as sc
import numpy as np
import sys
from sherman import SCR, save
from meter_ec import digest


def run(c):
    rt = sc.rt
    rt.initialize = sc.research_start.initialize
    st, proof, stations, _ = rt.start(c)
    w, src, g, i, last, tr, clock = st[:7]
    net = g.net
    k = g.channel_ids.index(528)
    u, v = map(g.node_ids.index, (376, 428))
    assert net.n[k] == 2 and (net.up[k], net.down[k]) == (u, v)
    sel = next(j for j, loc in enumerate(stations) if "Hunter Cut" in loc[0])
    assert stations[sel][1] == k
    branches = np.array([g.channel_ids.index(j) for j in [463, 543, 522, 523]])
    assert list(net.down[branches[::2]]) == [u, v] and list(net.up[branches[1::2]]) == [
        u,
        v,
    ]
    cells = np.where(
        [True, False, True, False], net.last[branches], net.first[branches]
    )
    records = []
    minimum = np.inf

    def audit(n, z, f, qe):
        nonlocal minimum
        minimum = min(minimum, z.c.min(), z.cn.min(), z.cp.min())
        assert np.isfinite(z.c).all() and np.isfinite(z.cn).all()
        records.append(
            (
                n,
                z.c[cells],
                z.c[[net.first[k], net.last[k]]],
                z.cn[[u, v]],
                z.v[[net.first[k], net.last[k]]],
                f[branches, [1, 0, 1, 0]] * [1, -1, 1, -1],
                f[k],
            )
        )

    rr, y, _, b = rt.qd.run(
        w, src, g, i, last, stations, every=3, start=tr, tally=audit
    )
    checks = rt.validate(c, st, proof, rr, y, b, minimum)
    with np.load(rt.HERE / (c + "-margin.npz")) as p:
        np.testing.assert_array_equal(clock[rr], p["t"])
        np.testing.assert_array_equal(y, p["y"])
    arrays = {
        name: np.asarray(r, dtype=float)
        for name, r in zip(
            "index ends reach junction volume arrivals q".split(), zip(*records)
        )
    }
    np.testing.assert_array_equal(np.asarray(rr), arrays["index"][2::3])
    np.testing.assert_allclose(
        y[:, sel], arrays["junction"][2::3, 1], atol=0.00001, rtol=0.0
    )
    save(
        c + "-hunter.json",
        dict(
            count=len(rr),
            salt=checks,
            site=sel,
            raw=stations[sel],
            length=net.length[k],
            digest={k: digest(a) for k, a in arrays.items()},
            time=digest(clock[rr]),
        ),
    )
    np.savez_compressed(SCR / (c + "-hunter.npz"), **arrays)


if __name__ == "__main__":
    c = sys.argv[1]
    with chdir(HIST / c):
        run(c)
