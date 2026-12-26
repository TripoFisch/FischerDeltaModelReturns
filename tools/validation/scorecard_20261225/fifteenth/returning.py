"""Resolved tidal excursions during salt return, driven by independent forcing."""

import sys
from unittest.mock import patch

import numpy as np
import reopen
import rhine
import transition
import wedge
from support import save

from period15 import OLD, source


def ramps(h, method):
    model, n = method.split("-")
    scale = int(n)
    # Follow the trailing four-tide mean of marine chloride. The first
    # two days are spin-up and used for the initial plume estimate.
    mean, base = transition.response(h, "cycle-4-17-20")

    def switch(x):
        a = np.clip((x - 17) / 3, 0, 1)
        return a * a * (3 - 2 * a)

    # Persist the estuarine freshwater anomaly after saline tides return.
    fresh = 1 - switch(mean)
    prior = np.maximum.accumulate(fresh)
    if model.startswith("spin"):
        prior[:] = fresh[0]
    extra = np.maximum(0, prior - fresh)
    if model.startswith("spin"):
        base = 440.0 - 385.0 * np.minimum(fresh, prior)
    if model.startswith("spinlag"):
        a = prior[0]
        decay = np.exp(-1 / (float(model[7:]) * 12.42 * 6))
        for i, f in enumerate(fresh):
            a += (1 - decay) * (min(prior[0], f) - a)
            extra[i] = max(0, a - f)
    if model.endswith("pulse"):
        # Smooth the change in the intrusion over its recovery interval.
        extra *= 4 * fresh
    if model.endswith("ebb"):
        extra *= 2 * np.clip(0.5 - (h[0] - np.mean(h[0, :288])) / 2, 0.0, 1.0)
    if model.endswith("flood"):
        extra *= 2 * np.clip(0.5 + (h[0] - np.mean(h[0, :288])) / 2, 0.0, 1.0)
    return mean, base + scale * extra


def run(p, method):
    if method in ("current", "cycle-4-17-20"):
        with patch.object(transition, "source", source):
            return transition.run(p, method)
    table = {}
    original = rhine.forcing
    native = rhine.NATIVE

    def forcing(p, t):
        a = original(p, t)
        table["salinity"], table["length"] = ramps(a[0], method)
        return a

    def build(*args, **kw):
        b = native(*args, **kw)

        class Estuary:
            i = 0

            def __getattr__(self, k):
                return getattr(b, k)

            def advance(self, dt, *args):
                b.set_dispersion_length(float(table["length"][self.i]))
                self.i += 1
                table["steps"] = self.i
                return b.advance(dt, *args)

        return Estuary()

    turbulent = wedge.turbulent_transfer

    def mix(block, incident, dt, diag):
        if method.startswith("spinmix"):
            step = table["steps"] - 1
            amp = float(method.split("-")[0][7:]) / 100
            x = np.clip(
                (table["length"][step] - 440.0) / float(method.split("-")[1]), 0.0, 1.0
            )
            dt *= 1 + (amp - 1) * x
        return turbulent(block, incident, dt, diag)

    with (
        patch.object(wedge, "turbulent_transfer", mix),
        patch.object(reopen, "source", source),
        patch.object(rhine, "forcing", forcing),
        patch.object(rhine, "NATIVE", build),
    ):
        r = reopen.run(p, transition.LOOP)
    assert table.pop("steps") == 1440
    if "trace" in sys.argv:
        r["transition"] = {k: v[:1440].round(6).tolist() for k, v in table.items()}
    return dict(r, trial=method)


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [s for s in sys.argv[2:] if s != "trace"] or OLD["nl"]:
        save(f"nl_{method}_{p}", run(p, method))
