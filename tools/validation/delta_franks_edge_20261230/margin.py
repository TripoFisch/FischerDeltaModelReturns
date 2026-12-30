"""Drive the unchanged Sturgeon flow and the previous dual-bed experiment with alternate geometry."""

import json
import sys
from pathlib import Path

import numpy as np
from forms import CHANNELS, LEGACY
from mud import Shelf, partitions
from paths import run
from replay import digest

PROFILE = Path(__file__).with_name("geometry.json")
MODES = ("cost", "distance", "higher_edge", "limited", "sound", "sound_floor", "strict")


class Margin(Shelf):
    def __init__(self, mode, surfaces, *args):
        super().__init__("split", *args)
        self.test = mode
        self.record = (
            PROFILE.with_name("soundings.json")
            if mode in ("sound", "sound_floor")
            else PROFILE
        )
        if mode == "strict":
            self.record = PROFILE.with_name("survey_edge.json")
        source = json.loads(self.record.read_bytes())
        if mode not in MODES or digest(LEGACY) != source["receipt"]["reference_sha256"]:
            raise ValueError("Unknown test or different source")
        rows = [s for n in CHANNELS for s in source["profiles"][mode][str(n)]]
        if len(rows) != len(self.cells):
            raise ValueError("Unexpected mesh")
        self.area = np.array([s["area"] for s in rows]).T
        self.r = np.array([s["relative_depth"] for s in rows]).T
        if mode == "strict":
            from edge import cap

            maximum = surfaces[self.names] / args[1].net.n[self.names]
            rows = [cap(b, a) for b, a in zip(rows, maximum, strict=True)]
            self.area = np.array([s["area"] for s in rows]).T
            self.r = np.array([s["relative_depth"] for s in rows]).T
            self.limit = float(
                np.max(
                    self.area[0] * maximum
                    - np.array([100 * s["shallow_n"] for s in rows])
                )
            )
            if self.limit > 1e-6:
                raise ValueError("Footprint exceeded")
        self.volume, self.flow, self.stress = partitions(self.area, self.r)
        self.footprint = np.zeros((2, len(self.cells)))

    def step(self, record, tr, geo, flow, dt):
        super().step(record, tr, geo, flow, dt)
        if self.clock[record] > self.issue:
            self.footprint[0] += geo.surface[record, self.names] / tr.net.n[self.names]
            self.footprint[1] += tr.v[self.cells]

    def budget(self):
        value = super().budget()
        shelf = value["shelf"]
        shelf["profile_sha256"] = digest(self.record)
        if self.test == "strict":
            shelf["max_overrun_m2"] = max(0.0, self.limit)
        for n in CHANNELS:
            mask = self.labels == n
            a, v = self.footprint[:, mask] / self.size
            where = shelf["areas"][str(n)]
            where["mean_surface_m2"] = float(a.sum())
            where["mean_volume_m3"] = float(v.sum())
            where["mean_protected_m2"] = float(a @ self.area[0, mask])
            where["mean_protected_m3"] = float(v @ self.volume[0, mask])
        return value


def areas(w, date):
    import pickle

    from fdmr_plugins.dsm2 import operated_quality as oq
    from replay import DATES, REFERENCE

    if date not in DATES:
        raise ValueError("Unexpected date")
    p = (w if date == "11-19" else w / date) / "network.pickle"
    cfg = json.loads(REFERENCE.read_bytes())["inputs"][date]
    if digest(p) != cfg["water_sha256"]:
        raise ValueError("Unexpected water")
    with p.open("rb") as stream:
        g, water, ch, z = pickle.load(stream)
    geo = oq.surface_exchange.sections(ch, z, water)
    return np.max(geo.surface[oq.clock_of(g, water) > cfg["issue"]], axis=0)


if __name__ == "__main__":
    for mode in sys.argv[4:] or MODES:
        dest = Path(sys.argv[2]) / mode
        dest.mkdir(exist_ok=True)

        def build(*args, test=mode):
            peak = areas(Path(sys.argv[1]), sys.argv[3]) if test == "strict" else None
            return Margin(test, peak, *args)

        print(mode, sys.argv[3], flush=True)
        run(Path(sys.argv[1]), dest, sys.argv[3], [7], factory=build, unaltered=False)
