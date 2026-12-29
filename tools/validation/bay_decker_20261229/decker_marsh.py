"""Split the old Decker salt inventory, never the solved water or any weir."""

import shutil

import numpy as np

from decker_io import NATIVE, SCRATCH, save, sha

PERIOD_S = 12.4206 * 3600
GROUP = "307aa86aa963dfdca94cbc7f101d85ed1b8de300b58d5400db4d67fd42860699"


def prepare():
    """Add two hooks to a disposable copy of the pinned transport solver."""
    target = SCRATCH / "engine/fdmr_plugins"
    rel = "transport/__init__.py"
    assert sha(NATIVE / rel) == GROUP
    path = target / rel
    if not target.exists():
        shutil.copytree(NATIVE, target)
    assert sha(path) == GROUP
    code = path.read_text()
    # The very same donor goes to the receiving node and into the pool's debit.
    donor = "o_node * self.cp[net.open_pool],"
    receiver = "                self.cp = mp / vp_b"
    assert code.count(donor) == 2 and code.count(receiver) == 1
    code = code.replace(
        donor,
        "o_node * (self.decker.donors(self.cp, net.open_pool) "
        'if hasattr(self, "decker") else self.cp[net.open_pool]),',
    )
    code = code.replace(
        receiver,
        receiver
        + """
                if hasattr(self, "decker"):
                    self.decker.advance(h, vp_a, vp_b, of, self.cn, p_in, p_out, self.cp)""",
    )
    path.write_text(code)
    save("engine.json", {"input": GROUP, "output": sha(path)})


def update(old, q, a, b, node, h, decay):
    """Return the two new concentrations for equal-volume halves.

    The archived storage is single precision. Honor its total at both times.
    The internal transfer uses the *difference* between opening fluxes, so
    half of any net volume rounding goes into each half and carries no salt.
    """
    flow = 0.5 * (q[0] - q[1])
    donor = 0 if flow > 0 else 1
    transfer = old[donor] * flow
    rate = np.maximum(q, 0) * node + np.minimum(q, 0) * old
    rate[0] -= transfer
    rate[1] += transfer
    new = (old * a + 2 * h * rate) / b
    if decay:
        # A symmetric exchange Q = V/(4T) damps their difference by exp(-dt/T).
        # Both halves remain the same volume at the end of each substep.
        mean = new.mean()
        new = mean + (new - mean) * np.exp(-h / PERIOD_S)
    return new


class Pool:
    def __init__(self, tr, g, mode):
        from fdmr_plugins import transport

        assert str(transport.__file__).startswith(str(SCRATCH / "engine/"))
        assert not tr.variance and mode in ("nullpool", "split", "tide")
        self.p = p = g.pool_names.index("decker_island")
        self.idx = np.flatnonzero(g.net.open_pool == p)
        self.nodes = g.net.open_node[self.idx]
        assert [g.node_ids[n] for n in self.nodes] == [414, 416]
        assert not (g.qext_pool & (g.qext_at == p)).any()
        self.halves = np.repeat(tr.cp[p], 2)
        self.mode = mode
        self.history = []
        self.peak = 0.0
        self.max_fraction = 0.0
        tr.decker = self

    def donors(self, cp, order):
        values = cp[order]
        values[self.idx] = self.halves
        return values

    def advance(self, h, start, end, flows, nodes, inflow, outflow, cp):
        p = self.p
        assert inflow[p] == outflow[p] == 0
        q = flows[self.idx]
        x = nodes[self.nodes]
        a, b = start[p], end[p]
        assert min(a, b) > 0
        leaving = np.maximum(-q, 0.0) + np.maximum(0.5 * (q - q[::-1]), 0.0)
        self.max_fraction = max(self.max_fraction, 2 * h * leaving.max() / a)
        assert self.max_fraction < 1
        new = update(self.halves, q, a, b, x, h, self.mode == "tide")
        # Independent aggregate pool accounting in the original solver includes
        # the two actual donor concentrations at both the debit and the credit.
        self.peak = max(self.peak, abs(new.mean() - cp[p]) / max(1, cp[p]))
        assert self.peak < 1e-10 and np.isfinite(new).all() and new.min() >= 0
        if self.mode == "nullpool":
            new[:] = cp[p]
        self.halves = new
        self.history.append((h, *q, *new, cp[p]))

    def diagnostics(self):
        x = np.array(self.history)
        return {
            "substeps": len(x),
            "internal_residual": self.peak,
            "peak_export_fraction": self.max_fraction,
            "peak_abs_difference": abs(x[:, 3] - x[:, 4]).max(),
            "mean_abs_difference": np.average(abs(x[:, 3] - x[:, 4]), weights=x[:, 0]),
            "minimum": x[:, 3:5].min(),
        }


if __name__ == "__main__":
    prepare()
