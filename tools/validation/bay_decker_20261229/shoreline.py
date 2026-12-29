"""Conservatively reassign a fixed amount of water between horizontal strips."""

import os
from pathlib import Path

import lanes
import numpy as np
from sensor import Meter

from decker_io import HOME, read

LABELS = ("fixed", "convey", "wet", "wideflow", "widewet", "anchored")


def fractions(area, convey):
    """Map three horizontal shares to the earlier equal-volume depth halves."""
    lower = 0.5 ** (1 + 1 / lanes.POWER)
    rates = np.r_[1 - lower, lower][:, None] * convey
    return np.tile(area / 2, 2), rates.ravel()


def table(mode):
    profiles = read(Path(os.environ["SHAPE"]) / "sections.json")["EMM"]
    lo, kl, _ = lanes.profile(profiles, 0, False)
    hi, kh, _ = lanes.profile(profiles, 1, False)
    if mode not in ("wideflow", "widewet", "anchored"):
        return np.array([0, 1]), np.array([lo, hi]), np.array([kl, kh])
    name = "anchored" if mode == "anchored" else "moving"
    data = read(HOME / (name + ".json"))
    assert data["supported"] and len(data["common"]) >= 10
    area, conveyance = zip(
        *(
            fractions(np.array(r["area"]), np.array(r["conveyance"]))
            for r in data["profile"]
        )
    )
    np.testing.assert_allclose(area[8], hi, rtol=0, atol=1e-14)
    np.testing.assert_allclose(conveyance[8], kh, rtol=0, atol=1e-14)
    return np.asarray(data["levels"]), np.array(area), np.array(conveyance)


def remap(cell_volume, values, old, new):
    """Overlap cumulative water intervals. Each transfer carries donor salt.

    The intervals are separately normalized at each depth. They lie in
    order from right to left. No instantaneous surface-to-bed transfer.
    """
    assert np.all(new > 0) and np.all(new[:3] == new[3:])
    left = np.r_[0, 2 * np.cumsum(old[:3])]
    right = np.r_[0, 2 * np.cumsum(new[:3])]
    left[-1] = right[-1] = 1.0
    overlap = np.minimum(right[1:, None], left[None, 1:])
    overlap -= np.maximum(right[:-1, None], left[None, :-1])
    matrix = np.maximum(overlap, 0) / (2 * new[:3, None])
    out = np.c_[values[:, :3] @ matrix.T, values[:, 3:] @ matrix.T]
    new_volume = cell_volume.sum(1)[:, None] * new
    before = (cell_volume * values).sum(1)
    after = (new_volume * out).sum(1)
    err = (abs(after - before) / np.maximum(1, before)).max()
    assert err < 1e-12 and np.isfinite(out).all() and out.min() >= 0
    return new_volume, out, err


class Margin(Meter):
    """Only the split changes. Keep hydraulic forcing and exchange geometry fixed."""

    def __init__(self, tr, g, j, c, mode):
        assert mode in LABELS
        super().__init__(tr, g, "test", "memory")
        self.j = j
        self.procedure = mode
        levels, area, convey = table(mode)
        with np.load(HOME / f"{c}-stage.npz") as f:
            # Stage of the end of each five-minute step, as for W.volume.
            z = f["stage"][1:]
        self.extrapolation = int(((z < levels[0]) | (z > levels[-1])).sum())
        self.areas = np.stack([np.interp(z, levels, col) for col in area.T], axis=1)
        self.rates = np.stack([np.interp(z, levels, col) for col in convey.T], axis=1)
        if mode in ("fixed", "convey", "wideflow"):
            self.areas[:] = self.rows[j][1]
        if mode == "fixed":
            self.rates[:] = self.rows[j][2]
        if mode in ("wideflow", "widewet", "anchored"):
            assert self.extrapolation == 0
        self.position = 0
        self.peak_transfer = 0
        self.error = 0.0

    def advance(self, w):
        if not self.active:
            self.activate()
        j = self.j
        idx, old, _, *detail = self.rows[j]
        a, k = self.areas[self.position], self.rates[self.position]
        self.position += 1
        if not np.array_equal(a, old):
            cells = self.parts[j]
            v, x, error = remap(self.tr.v[cells], self.tr.c[cells], old, a)
            self.tr.v[cells], self.tr.c[cells] = v, x
            self.error = max(self.error, error)
            self.peak_transfer = max(self.peak_transfer, 0.5 * abs(a - old).sum())
        self.rows[j] = (idx, a, k, *detail)
        return super().advance(w)

    def diagnostics(self):
        assert self.position == len(self.areas)
        return {
            "steps": self.position,
            "clipped": self.extrapolation,
            "remap_residual": self.error,
            "peak_water_reallocated": self.peak_transfer,
            "left_storage": [2 * self.areas[:, 2].min(), 2 * self.areas[:, 2].max()],
            "left_flow": [
                self.rates[:, [2, 5]].sum(1).min(),
                self.rates[:, [2, 5]].sum(1).max(),
            ],
        }
