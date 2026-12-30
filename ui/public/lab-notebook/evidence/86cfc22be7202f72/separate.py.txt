"""Exploratory paired location contrasts on top of the common mechanism."""

import sys
from pathlib import Path

from forms import CHANNELS
from mud import Shelf, partitions
from paths import run

SINGLE = tuple("only_" + str(n) for n in CHANNELS)


class Local(Shelf):
    def __init__(self, branch, *args):
        super().__init__("split", *args)
        if branch not in CHANNELS:
            raise ValueError("Unregistered channel")
        # Equal-depth patches reproduce the reference increment on the other branch.
        self.r[:, self.labels != branch] = 1.0
        self.volume, self.flow, self.stress = partitions(self.area, self.r)
        self.variant = "only_" + str(branch)

    def budget(self):
        report = super().budget()
        report["shelf"]["test"] = self.variant
        return report


def execute(w, out, date, channel):
    dest = out / ("only_" + str(channel))
    dest.mkdir(exist_ok=True)

    def factory(*args):
        return Local(channel, *args)

    run(w, dest, date, [7], factory=factory, unaltered=False)


if __name__ == "__main__":
    execute(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
