"""A conservative convex blend on donor faces, independent of forecast date."""

import os, sys
from pathlib import Path
import numpy as np
from unittest.mock import patch
import branch_front as core
from sherman import SCR, save
from reach_policy import Policy


class Clock(Policy):
    def __init__(self, tr, channels, key):
        super().__init__(tr, channels, "mean")
        self.ch = i = np.array(channels)
        self.slot = np.full(len(self.net.n), -1, int)
        self.slot[i] = np.arange(len(i))
        self.armname = key
        self.weight = np.ones(len(i))
        self.statistics = []
        self.elapsed = 0.0
        self.previous = []
        self.last = 0.0
        self.age = np.zeros(len(i))
        self.end_idx = np.flatnonzero(self.ends_mask)
        self.edge_chan = self.slot[self.net.channel_of[self.net.end_cell[self.end_idx]]]
        assert np.min(self.edge_chan) >= 0

    def begin(self, qu, qd, qf, ex):
        super().begin(qu, qd, qf, ex)
        self.a = qu[self.ch]
        self.b = qd[self.ch]
        self.start = self.elapsed
        mean = 0.5 * (self.a + self.b)
        self.previous.append(mean)
        if len(self.previous) > 13:
            self.previous.pop(0)
        old = np.array(self.previous)
        self.reversal = np.any(old * mean < 0, axis=0)
        self.strong = np.max(abs(old), axis=0) > 0
        mag = abs(mean) / np.maximum(1e-7, np.max(abs(old), axis=0))
        self.turning = np.where(self.reversal & self.strong, mag, 0)
        self.internal = np.flatnonzero(self.replace)
        self.inner_chan = self.slot[self.net.channel_of[self.donor[self.internal]]]
        assert np.min(self.inner_chan) >= 0

    def ends(self, c, values, h, volumes):
        self.steps += 1
        v = np.bincount(
            self.net.channel_of, weights=volumes, minlength=len(self.net.n)
        )[self.ch]
        assert v.min() > 0
        k = self.armname
        a, b = self.a, self.b
        gross = np.maximum(b, 0) + np.maximum(-a, 0)
        through = np.where(a * b <= 0, 0, np.minimum(abs(a), abs(b)))
        rate = gross if "gross" in k else through
        if k.startswith("shared"):
            # Inter-reach transfers must not renew the entire collective region.
            # Only ends facing an exterior junction are eligible. A mixed node
            # may be partly shared, so net its entering and leaving water first.
            node = np.r_[self.net.up[self.ch], self.net.down[self.ch]]
            net = np.bincount(node, weights=np.r_[a, -b])
            out = -np.minimum(0, net).sum()
            both = min(out, np.maximum(0, net).sum())
            hazard = (out if "gross" in k else both) / v.sum()
        else:
            hazard = rate / v
        self.age += h * hazard
        self.weight = np.exp(-self.age)
        if k == "off":
            self.weight[:] = 0
        if k == "reversal":
            self.weight = self.turning
        assert 0 <= self.weight.min() <= self.weight.max() <= 1
        if self.elapsed == self.start:
            self.statistics.append(self.weight.copy())
        self.elapsed += h
        r = values.copy()
        j = self.end_idx
        r[j] += self.weight[self.edge_chan] * (c[self.net.end_cell[j]] - r[j])
        return r

    def inside(self, c, values, upstream):
        result = values.copy()
        j = self.internal
        result[j] += self.weight[self.inner_chan] * (upstream[j] - result[j])
        return result


def launch(c, key):
    holder = []

    def create(tr, chan, method):
        obj = Clock(tr, chan, key)
        holder.append(obj)
        return obj

    class Output:
        def __truediv__(self, name):
            assert name == c + "-flat.npz"
            return SCR / (c + "-" + key + ".npz")

    def note(name, d):
        obj = holder[0]
        w = np.array(obj.statistics)
        assert len(w) == obj.calls and abs(obj.elapsed - 300 * len(w)) < 0.01
        if key == "off":
            assert d["peak_change"] == 0
        d.update(
            method=key,
            mean_weight=w.mean(0).tolist(),
            last_weight=w[-1].tolist(),
            at_day=[w[k].tolist() for k in (0, 287, 1439, 2879)],
            elapsed=obj.elapsed,
        )
        save(c + "-" + key + "-checks.json", d)

    with (
        patch.object(core, "Policy", create),
        patch.object(core, "SCR", Output()),
        patch.object(core, "save", note),
    ):
        core.run(c, "flat")


if __name__ == "__main__":
    case = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / case)
    for arm in sys.argv[2:]:
        launch(case, arm)
        print(case, arm, "checked", flush=True)
