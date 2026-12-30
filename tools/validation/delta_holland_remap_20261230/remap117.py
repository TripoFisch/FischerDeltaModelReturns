"""Transfer suspended inventories with matched archives and the full active bed."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import precondition
import sources117 as study
from fdmr_plugins.dsm2 import qual_driver as qd
from sources117 import DATES

PATTERN = ("local", "global")
EARLIER = ("history", "matched")
MODES = PATTERN + EARLIER
OLD = (
    Path(__file__).resolve().parent.parent
    / "delta_holland_supply_20261230"
    / "results.json"
)


def stock(v, c, w):
    """Retain mass separately within each compartment of the same geometry."""
    if not (v.shape == c.shape == w.shape) or not all(
        np.all(np.isfinite(x) & (x >= 0.0)) for x in (v, c, w)
    ):
        raise ValueError("Invalid volume or concentration")
    amount = v * c
    if np.any((w == 0.0) & (amount > 0.0)):
        raise ValueError("No destination water for suspended mass")
    result = np.divide(amount, w, out=np.zeros_like(amount, dtype=float), where=w > 0.0)
    np.testing.assert_allclose(result * w, amount, rtol=1.0e-12, atol=1.0e-12)
    return result


def move(before, after, mode):
    if mode not in MODES:
        raise ValueError("Unregistered transfer")
    np.testing.assert_array_equal(before.net.n, after.net.n)
    np.testing.assert_array_equal(before.net.channel_of, after.net.channel_of)

    def fields(o):
        return [(o.v, o.c), (o.vp, o.cp), *zip(o.vb, o.cb, strict=True)]

    left, right = fields(before), fields(after)
    parts = list(zip(left, right, strict=True))
    start = before.mass()
    prior = sum(float((w * c).sum()) for (v, c), (w, d) in parts)
    scale = start / prior if mode == "global" and prior > 0.0 else 1.0
    diff = []
    for (v, c), (w, d) in parts:
        projected = stock(v, c, w)
        d[:] = scale * c if mode == "global" else projected
        if not np.isfinite(d).all() or (d < 0.0).any():
            raise ValueError("Invalid transfer")
        diff.append(v * c - w * d)
    after.cn[:] = before.cn * scale
    changes = np.concatenate(diff)
    relative = abs(after.mass() - start) / max(start, 1.0)
    assert relative < 1.0e-10
    return {
        "anchored_kg": float(after.mass() / 1000.0),
        "scale": float(scale),
        "naive_reset_kg": float((prior - start) / 1000.0),
        "volume_reanchoring_kg": float((after.mass() - start) / 1000.0),
        "relative_join_error": relative,
        "redistributed_kg": float(abs(changes).sum() / 2000.0),
        "largest_change_kg": float(abs(changes).max() / 1000.0),
        "dry_source": sum(int((v == 0).sum()) for v, c in left),
        "dry_target": sum(int((v == 0).sum()) for v, c in right),
        "boundary_peak_before": max(float(c.max(initial=0.0)) for v, c in left),
        "boundary_peak_after": max(float(c.max(initial=0.0)) for v, c in right),
        "water_difference_m3": sum(float((w - v).sum()) for (v, c), (w, d) in parts),
        "gross_water_difference_m3": sum(
            float(abs(w - v).sum()) for (v, c), (w, d) in parts
        ),
    }


def replay(w, previous, folder, day, mode, state, bed, details):
    original = qd.Transport.__init__
    record = {}

    def initialize(self, *args, **kwargs):
        original(self, *args, **kwargs)
        if record:
            raise RuntimeError("Unexpected second transport initialization")
        record.update(move(state, self, mode))
        print(day, mode, "join", record, flush=True)

    class Spin(study.Inventory):
        def __init__(self, case, *args):
            super().__init__(case, *args)
            assert not self.base.bed.any() and self.base.bed.shape == bed.shape
            self.base.bed[:] = bed
            self.opening = float(self.base.bed.sum())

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
        study.run(w, previous, folder, day, [mode])
    file = folder / mode / (day + ".json")
    result = json.loads(file.read_bytes())
    result["conditioning"] = {**details, **record}
    check = result["closure"]
    assert abs(check["mass_start"] / 1000.0 - details["suspended_kg"]) < 1.0e-5
    assert (
        abs(check["absolute_final_bed_kg"] - check["bed_kg"] - details["bed_kg"])
        < 1.0e-6
    )
    file.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def run(w, previous, folder, day, modes):
    if day not in DATES or not set(modes) <= set(MODES):
        raise ValueError("Unsupported trial")
    if any(mode in PATTERN for mode in modes):
        values = precondition.prepare(w, day)
        old = json.loads(OLD.read_bytes())[day]["ledger"]["cycle"]["conditioning"]
        assert all(v == old[k] for k, v in values[2].items())
        for mode in modes:
            if mode in PATTERN:
                replay(w, previous, folder, day, mode, *values)
        del values
    for mode in modes:
        if mode in EARLIER:
            from predecessor import history

            replay(w, previous, folder, day, mode, *history(w, day, mode))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4], sys.argv[5:] or PATTERN)
