"""Endpoint verification for free one-way orifices. Never clip hydraulic flow."""

from pathlib import Path
import os
import sys
from unittest.mock import patch
import numpy as np
from fdmr_plugins.dsm2 import operate
import fdmr_py
from clock_trial import Trace
import layout_review as layout
from breach import save, HERE


class Endpoints(Trace):
    def configure(self, net, run, specs):
        p = net.pool_names.index("discovery_bay")
        sizes = operate.pool_sizes(net, specs)
        self.start = sum(sizes[:p]) + p
        gates = [
            (i, j)
            for i, (_, ports, _) in enumerate(net.pools)
            for j, (_, a, b, prm, _) in enumerate(ports)
            if prm < 0 and (a > 0) != (b > 0)
        ]
        assert gates == [(p, 0)]
        self.node, self.coef, rev, _, facing = net.pools[p][1][0]
        assert not facing and self.coef > 0 and rev == 0.0
        assert net.node_ids[self.node] == 197 and sizes[p] == 3
        self.law = []
        np.testing.assert_allclose(
            self.sv.elements()[self.start : self.start + 3], run.initial[2][p]
        )

    def step(self, params, inflow):
        n = super().step(params, inflow)
        z, q = self.sv.elements()[self.start : self.start + 2]
        dh = self.sv.node_levels()[self.node] - z
        self.law.append((q, dh))
        return n

    def check(self, c, arm):
        q, h = np.array(self.law).T
        scale = (2 * 9.81) ** 0.5 * self.coef
        a = q / scale
        b = a * abs(a) - h
        res = abs(np.minimum(a, b))
        name = c + "-" + arm + "-law"
        save(
            name + ".json",
            dict(
                count=len(q),
                worst=float(res.max()),
                rms=np.mean(res**2) ** 0.5,
                negative=int((q < -1.0e-9).sum()),
                lowest=float(q.min()),
                highest=float(q.max()),
                opened=int((q > 1.0e-9).sum()),
                bad=int((res > 1e-4).sum()),
            ),
        )
        np.savez_compressed(HERE / (name + ".npz"), q=q, head=h)


def run(pkg, c, method):
    assert (
        Path(fdmr_py.__file__).resolve().parent
        == Path(os.environ["RESEARCH"]) / "build/valve"
    )
    base = "valve" + method
    if method != "control":
        os.environ["DELTA_RESEARCH_VALVE"] = method
    else:
        os.environ.pop("DELTA_RESEARCH_VALVE", None)
    for arm in (base, base + "shut"):
        with patch.object(layout, "Steps", Endpoints):
            layout.trial(pkg, c, arm, base=base, tol=1.0e-4, collect=True)


if __name__ == "__main__":
    for m in sys.argv[3:]:
        run(Path(sys.argv[1]), sys.argv[2], m)
