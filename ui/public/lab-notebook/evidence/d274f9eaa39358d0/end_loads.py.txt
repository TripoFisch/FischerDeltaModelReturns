"""Accumulate the identical advective transfers used for both donor and receiver."""

from pathlib import Path
import sys, os
from branch_front import BRANCHES, Policy, start, rt
import numpy as np
from sherman import SCR, save


class Load(Policy):
    def __init__(self, tr, channels, mode):
        super().__init__(tr, channels, mode)
        self.tr = tr
        self.j = np.array(channels)
        self.out = []
        self.tally = []
        # Other fork corrections may be enabled elsewhere on this date.
        # The ledger is valid only if none writes to a selected cell.
        if tr.split is not None:
            assert not np.intersect1d(
                self.cells, np.array(tr.split.cells, dtype=int)
            ).size

    def begin(self, qu, qd, qf, ex):
        super().begin(qu, qd, qf, ex)
        self.out.append(np.zeros((5, 2)))
        self.q = np.stack([qu[self.j], qd[self.j]], axis=1)
        self.tally.append(self.q)

    def ends(self, c, v, h, volume):
        f = super().ends(c, v, h, volume)
        self.flux = np.stack([f[self.j], f[self.j + len(self.net.n)]], axis=1)
        self.interval = h
        return f

    def inside(self, c, values, upstream):
        result = super().inside(c, values, upstream)
        donor = self.flux.copy()
        for k, nodes in enumerate([self.net.up, self.net.down]):
            outgoing = self.q[:, k] > 0 if not k else self.q[:, k] < 0
            donor[outgoing, k] = self.tr.cn[nodes[self.j[outgoing]]]
        self.out[-1] += self.q * donor * self.interval
        return result


def run(c, key):
    st, proof, obs, _ = start(c)
    w, src, g, i, last, tr, clock, *_ = st
    obj = Load(tr, [g.channel_ids.index(j) for j in BRANCHES], key)
    lo = float("inf")

    def survey(j, t, *args):
        nonlocal lo
        lo = min(lo, t.c.min(), t.cn.min(), t.cp.min())

    rr, y, _, b = rt.qd.run(w, src, g, i, last, obs, every=3, start=tr, tally=survey)
    v = rt.validate(c, st, proof, rr, y, b, lo)
    with np.load(SCR / (c + "-" + key + ".npz")) as z:
        np.testing.assert_array_equal(y, z["y"])
        np.testing.assert_array_equal(clock[rr], z["t"])
    rates = np.asarray(obj.tally)
    totals = np.array(obj.out)
    assert rates.shape == (last - i, 5, 2)
    assert np.isfinite(totals).all()
    np.testing.assert_allclose(rates, w.flow[i + 1 : last + 1, obj.j, :])
    np.savez_compressed(
        SCR / (c + "-" + key + "-loads.npz"),
        q=rates,
        loads=totals,
        keys=BRANCHES,
        t=clock[i + 1 : last + 1],
        residual=v["residual"],
    )
    print(c, key, abs(totals).max(), v["residual"])


if __name__ == "__main__":
    case = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / case)
    for k in sys.argv[2:]:
        run(case, k)
