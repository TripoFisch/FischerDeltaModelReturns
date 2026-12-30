"""Project passive loop origin preferences onto instantaneous paired water transfers."""

import json
import sys
from functools import partial
from pathlib import Path
from unittest.mock import patch

import momentum216
import node
import numpy as np
from circulation import MODES
from paths import run
from replay import DATES

CASES = ("identity", *MODES)


def prefer(q, total, tags):
    """Direction by difference in donor shares. Retain all parcel row and column sums."""
    donors = [i for i, v in enumerate(q) if v > 0.0]
    receivers = [i for i, v in enumerate(q) if v < 0.0]
    if len(donors) != 2 or len(receivers) != 2 or total <= 1.0e-9:
        return None
    i, k = donors
    j, l = receivers
    w = 0.5 * ((tags[j, i] - tags[j, k]) - (tags[l, i] - tags[l, k]))
    if abs(w) > 1 + 1.0e-7:
        raise ValueError("Tag preference outside bounds")
    w = max(-1.0, min(1.0, w))
    plus = min(-q[i] * q[l], -q[k] * q[j]) / total
    minus = min(-q[i] * q[j], -q[k] * q[l]) / total
    z = w * (plus if w >= 0 else minus)
    assert -minus <= z <= plus
    return i, k, j, l, float(z)


class Project(momentum216.Momentum):
    def __init__(self, *args, archive, **kwargs):
        super().__init__(*args, **kwargs)
        self.times = archive["time"]
        self.tags = archive["tags"]
        self.netq = archive["net"]
        self.start = int(np.searchsorted(self.clock, self.issue, side="right"))
        np.testing.assert_array_equal(self.clock[self.start :], self.times)
        self.log["port_discrepancy_m3s"] = 0.0

    def choose(self, q, c, total, mode):
        idx = self.rec - self.start
        assert self.clock[self.rec] == self.times[idx]
        diff = max(abs(v - self.netq[idx, n]) for n, v in enumerate(q))
        assert diff < 1.0e-6, diff
        row = self.log
        row["port_discrepancy_m3s"] = max(row["port_discrepancy_m3s"], diff)
        pair = prefer(q, total, self.tags[idx])
        if pair is not None and self.variant == "identity":
            pair = (*pair[:4], 0.0)
        if pair is not None and pair[:4] == (1, 2, 0, 3):
            row["joint_supply_s"] += self.dt
            if pair[4] != 0:
                row["favor265_s" if pair[4] > 0 else "favor268_s"] += self.dt
        return pair

    def report(self):
        row = super().report()
        for key in ("alignment", "hydraulic_mean_m2", "max_speed_m_s"):
            row.pop(key)
        return row


def simulate(w, root, day, modes):
    if day not in DATES or not set(modes) <= set(CASES):
        raise ValueError("Unsupported run")
    for mode in modes:
        tag = mode if mode != "identity" else "inertia"
        out = root / mode
        out.mkdir(exist_ok=True)
        with np.load(root / (day + "-" + tag + ".npz")) as src:
            builder = partial(Project, archive=src)
            print(mode, flush=True)
            with (
                patch.object(momentum216, "Momentum", builder),
                patch.object(node, "observe", partial(momentum216.observe, mode=mode)),
            ):
                run(w, out, day, [7], unaltered=mode == "identity")
        log = out / (day + "-routes.json")
        assert json.loads(log.read_text())["case"] == mode


if __name__ == "__main__":
    simulate(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or CASES)
