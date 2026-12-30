"""Use bounded dual-bed stocks only on the wetted area supported by each test."""

import json
import sys
from pathlib import Path

import numpy as np
from edge import cap
from forms import CHANNELS, LEGACY
from margin import Margin, areas
from mud import partitions
from paths import run
from replay import digest
from routes import ROUTES
from width import MODES

PROFILE = Path(__file__).with_name("geometry.json")


class Width(Margin):
    def __init__(self, mode, surfaces, *args):
        super().__init__("strict", surfaces, *args)
        self.test = mode
        self.record = (
            PROFILE if mode not in ROUTES else PROFILE.with_name(mode + ".json")
        )
        source = json.loads(self.record.read_bytes())
        if (
            mode not in MODES + ROUTES
            or digest(LEGACY) != source["receipt"]["reference_sha256"]
        ):
            raise ValueError("Unknown test or different source")
        rows = [s for n in CHANNELS for s in source["profiles"][mode][str(n)]]
        maximum = surfaces[self.names] / args[1].net.n[self.names]
        rows = [cap(b, a) for b, a in zip(rows, maximum, strict=True)]
        self.area = np.array([s["area"] for s in rows]).T
        self.r = np.array([s["relative_depth"] for s in rows]).T
        self.limit = float(
            np.max(
                self.area[0] * maximum - np.array([100 * s["shallow_n"] for s in rows])
            )
        )
        if self.limit > 1e-6:
            raise ValueError("Footprint exceeded")
        self.volume, self.flow, self.stress = partitions(self.area, self.r)

    def budget(self):
        result = super().budget()
        result["shelf"]["max_overrun_m2"] = max(0.0, self.limit)
        return result


if __name__ == "__main__":
    w, out = map(Path, sys.argv[1:3])
    date = sys.argv[3]
    peak = areas(w, date)
    for mode in sys.argv[4:] or MODES + ROUTES:
        if mode not in MODES + ROUTES:
            raise ValueError("Unexpected case")
        dest = out / mode
        dest.mkdir(exist_ok=True)

        def build(*args, test=mode):
            return Width(test, peak, *args)

        print(mode, date, flush=True)
        run(w, dest, date, [7], factory=build, unaltered=False)
