"""Repeat a branch treatment grouping only common-node sibling ports."""

import sys
from pathlib import Path

import numpy as np


def identity(net, groups):
    count = len(net.n)
    parent = np.arange(2 * count)
    for members in groups:
        for end in (0, count):
            indices = np.array(members) + end
            for n in np.unique(net.end_node[indices]):
                which = indices[net.end_node[indices] == n]
                parent[which] = which[0]
    assert np.array_equal(net.end_node[parent], net.end_node)
    return parent


def run(case, area, arms):
    import run_parallel
    import run_reach
    from fdmr_plugins import transport
    from lanes import Lanes
    from parallel import Parallel

    assert Path(transport.__file__).resolve().is_relative_to(Path("grouped").resolve())

    def group(cls):
        activate = cls.activate

        def checked(self):
            activate(self)
            net = self.tr.net
            groups = (
                [x[0] for x in self.rows.values()]
                if cls is Lanes
                else list(zip(self.ids, self.more))
            )
            net.parent_ports = identity(net, groups)

        cls.activate = checked

    group(Lanes)
    group(Parallel)
    for arm in arms:
        runner = run_parallel if arm in run_parallel.ARMS else run_reach
        runner.perform(case, area, arm, "group-")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3:])
