"""Build a synthetic earlier state from the already-open first twelve pre-issue tides."""

import json
import pickle
import sys
from pathlib import Path
from unittest.mock import patch

import sources117 as study
from fdmr_plugins.dsm2 import qual_driver as qd
from sources117 import DATES, REFERENCE, ROOT, delta, digest, oq, signature

MODES = ("cycle", "suspension")


def prepare(w, day):
    if day not in DATES:
        raise ValueError(day)
    ref = json.loads(REFERENCE.read_bytes())["inputs"][day]
    folder = w if day == "11-19" else w / day
    src = folder / "wired" / oq.INPUT
    path = folder / "network.pickle"
    if digest(path) != ref["water_sha256"] or digest(src) != ref["input_sha256"]:
        raise ValueError("Unverified replay")
    with path.open("rb") as stream:
        g, h, ch, z = pickle.load(stream)
    times = oq.clock_of(g, h)
    stop = 1 + 12 * 745 // 5
    assert times[stop] - times[1] == 149 * 3600 and times[stop] < ref["issue"]
    cfg = delta.load(ROOT / "regions/sf-bay-delta")
    source, first, bed = oq.forcing(json.loads(src.read_bytes()), cfg, "ssc", g, times)
    sections = oq.surface_exchange.sections(ch, z, h)

    def step(record, tr, flow, *_):
        assert times[record] < ref["issue"]
        bed.step(record, tr, sections, flow, 300.0)

    _, _, state, ledger = qd.run(
        h,
        source,
        g,
        1,
        stop,
        [],
        first,
        every=h.records,
        tally=step,
        concentration_unit=oq.LAYERS["ssc"][1],
    )
    err = abs(ledger["unaccounted"] - bed.transferred) / max(
        abs(ledger["mass_start"]) + abs(ledger["in"]) + abs(bed.transferred), 1.0
    )
    assert err < 1.0e-7
    info = {
        "start": int(times[1]),
        "end": int(times[stop]),
        "issue": int(ref["issue"]),
        "relative_error": float(err),
        "suspended_kg": float(state.mass() / 1000.0),
        "bed_kg": float(bed.bed.sum()),
        "fields": {k: signature(getattr(state, k)) for k in ("c", "cp", "cn")},
    }
    return state, bed.bed.copy(), info


def run(w, previous, folder, day, modes):
    if not set(modes) <= set(MODES):
        raise ValueError("Unknown conditioning mode")
    state, stock, details = prepare(w, day)
    print(day, details, flush=True)
    original = qd.Transport.__init__
    record = {}

    def initialize(self, *args, **kwargs):
        original(self, *args, **kwargs)
        for key in ("c", "cp", "cn"):
            getattr(self, key)[:] = getattr(state, key)
        for x, y in zip(self.cb, state.cb, strict=True):
            x[:] = y
        record["anchored_kg"] = float(self.mass() / 1000.0)
        record["volume_reanchoring_kg"] = (
            record["anchored_kg"] - details["suspended_kg"]
        )

    class Spin(study.Inventory):
        def __init__(self, mode, *args):
            super().__init__(mode, *args)
            assert not self.base.bed.any()
            if mode == "cycle":
                self.base.bed[:] = stock
            self.opening = float(self.base.bed.sum())
            record["included_bed_kg"] = self.opening

        @property
        def transferred(self):
            return super().transferred + 1000.0 * self.opening

        def budget(self):
            values = super().budget()
            values["absolute_final_bed_kg"] = values["bed_kg"]
            values["bed_kg"] -= self.opening
            return values

    with (
        patch.object(study, "Inventory", Spin),
        patch.object(study, "CASES", MODES),
        patch.object(qd.Transport, "__init__", initialize),
    ):
        for mode in modes:
            study.run(w, previous, folder, day, [mode])
            file = folder / mode / (day + ".json")
            result = json.loads(file.read_bytes())
            result["conditioning"] = {**details, **record}
            check = result["closure"]
            assert abs(check["mass_start"] / 1000.0 - record["anchored_kg"]) < 1.0e-6
            assert (
                abs(
                    check["absolute_final_bed_kg"]
                    - check["bed_kg"]
                    - record["included_bed_kg"]
                )
                < 1.0e-6
            )
            file.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
            print(day, mode, record, flush=True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4], sys.argv[5:] or MODES)
