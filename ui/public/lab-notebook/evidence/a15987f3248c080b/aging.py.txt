"""Two accessible layers on the same water and sediment inputs as Holland Cut."""

from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import replay

CHOICES = ("both", "equal", "tide", "day", "depth")


def exchange(fresh, old, scale, stress, ratio, exponent):
    """Return surviving stocks, releases and transfer, in kg before new deposit."""
    possible = scale * np.maximum(stress - 1.0, 0.0)
    face = np.minimum(fresh, possible)
    time_left = np.divide(
        possible - face, possible, out=np.zeros_like(face), where=possible > 0
    )
    deep = np.minimum(old, scale * time_left * np.maximum(stress / ratio - 1.0, 0.0))
    rest = fresh - face
    move = rest * -np.expm1(-exponent)
    return rest - move, old - deep + move, face, deep, move


DRAG = ("rough", "smooth", "width")


def partition(mode, total, speed, depth, width, perimeter):
    """Leave unsupported cells unchanged. Only the force used for erosion changes."""
    if mode == "width":
        fraction = np.divide(
            width,
            perimeter,
            out=np.ones_like(width),
            where=(perimeter > 0) & (width > 0),
        )
        return total * np.minimum(fraction, 1.0)
    z0 = {"rough": 1e-4, "smooth": 1e-5}[mode]
    ratio = depth / z0
    r = np.maximum(30.0, ratio)
    log_law = 1000.0 * (0.4 * speed / (np.log(r) - 1.0 + 1.0 / r)) ** 2
    return np.where((ratio >= 30.0) & (width > 0), np.minimum(total, log_law), total)


SMALL = 0.76
LARGE = 1.0 - SMALL
SLOW = 1.63e-3
FAST = 2.25e-3
MEAN = SMALL * SLOW + LARGE * FAST
SPEEDS = {
    "small": SLOW,
    "large": FAST,
    "mean": MEAN,
    "scaled_small": SLOW * 0.00025 / MEAN,
    "scaled_large": FAST * 0.00025 / MEAN,
}
PAIRS = {"field": ("small", "large"), "scaled": ("scaled_small", "scaled_large")}
FLOCS = tuple(SPEEDS) + tuple(PAIRS)


class Layered(replay.Intervention):
    def __init__(self, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        self.old = np.zeros_like(base.bed)
        self.fresh = None
        self.totals = np.zeros((2, 2))

    def step(self, record, tr, geo, flow, dt):
        b = self.base
        if self.clock[record] <= self.issue:
            super().step(record, tr, geo, flow, dt)
            if self.initial is not None:
                self.fresh = b.bed.copy()
            return
        net = tr.net
        ch = net.channel_of
        top = geo.surface[record, ch] / net.n[ch]
        cross = tr.v / net.dx
        frac = (np.arange(net.cells) - net.first[ch] + 0.5) / net.n[ch]
        q = flow[ch, 0] * (1.0 - frac) + flow[ch, 1] * frac
        inv = np.divide(1.0, cross, out=np.zeros_like(cross), where=cross > 0)
        shear = (
            9810.0
            * (geo.manning[ch] * q * inv) ** 2
            * np.cbrt(geo.perimeter[record, ch] * inv)
        )
        if self.mode in DRAG:
            width = top / net.dx
            depth = np.divide(tr.v, top, out=np.zeros_like(top), where=top > 0)
            shear = partition(
                self.mode, shear, q * inv, depth, width, geo.perimeter[record, ch]
            )
        settling = np.divide(
            b.ws * dt * top, tr.v, out=np.zeros_like(top), where=tr.v > 0
        )
        if self.mode in SPEEDS:
            settling *= SPEEDS[self.mode] / b.ws
        clock = {
            "both": 0.0,
            "equal": dt / (745 * 60),
            "tide": dt / (745 * 60),
            "day": dt / 86400,
            "depth": settling,
        }["both" if self.mode in DRAG or self.mode in SPEEDS else self.mode]
        ratio = 1.0 if self.mode == "equal" else 2.0
        self.fresh, self.old, face, deep, move = exchange(
            self.fresh, self.old, dt * top * b.coefficient, shear / b.tau, ratio, clock
        )
        ix = self.local
        self.totals += [[move.sum(), deep.sum()], [move[ix].sum(), deep[ix].sum()]]
        erosion = face + deep
        suspended = tr.c * tr.v / 1000.0
        deposit = suspended * -np.expm1(-settling)
        self.fresh += deposit
        b.bed[:] = self.fresh + self.old
        if min(self.old.min(), self.fresh.min()) < 0 or not np.isfinite(b.bed).all():
            raise ValueError("Bed cannot be negative or nonfinite")
        tr.c[:] = np.divide(
            1000.0 * (suspended - deposit + erosion),
            tr.v,
            out=np.zeros_like(top),
            where=tr.v > 0,
        )
        b.eroded += float(erosion.sum())
        b.deposited += float(deposit.sum())
        b.transferred = -1000.0 * float(b.bed.sum())
        self.trace[record] = [
            erosion[ix].sum(),
            deposit[ix].sum(),
            b.bed[ix].sum(),
            float(shear[ix].mean()),
            float((suspended - deposit + erosion)[ix].sum()),
        ]

    def budget(self):
        report = super().budget()
        for (k, mask), (m, e) in zip(
            [("network", slice(None)), ("holland", self.local)],
            self.totals,
            strict=True,
        ):
            last = self.old[mask].sum()
            if abs(m - e - last) > 1e-4:
                raise ValueError("Old layer mass imbalance")
            report[k] = dict(
                aged_kg=m, returned_kg=e, remaining_kg=last, error_kg=m - e - last
            )
        return report


def run(w, out, date, modes):
    # Single process. Reuse the exact water loader, checks, ledgers and serialization.
    with patch.multiple(
        replay, Intervention=Layered, MODES=CHOICES + DRAG + tuple(SPEEDS)
    ):
        replay.replay(w, out, date, modes)
    if "equal" in modes:
        with (
            np.load(out / (date + "-both.npz")) as a,
            np.load(out / (date + "-equal.npz")) as b,
        ):
            np.testing.assert_allclose(a["ssc"], b["ssc"], rtol=2e-7, atol=2e-7)


if __name__ == "__main__":
    run(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        sys.argv[3],
        sys.argv[4:] or CHOICES + DRAG,
    )
