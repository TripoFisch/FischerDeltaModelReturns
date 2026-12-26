"""Oude Maas and storm-barrier trials."""

import sys
from unittest.mock import patch

import numpy as np
import oude
import rhine
from support import save

from period13 import OLD, source


def run(p, method, track=False):
    action = oude.apertures
    flags = method.split("-")

    def gates(stamp):
        a = action(stamp)
        for f in a:
            leak = next((int(m[3:]) / 100 for m in flags if m.startswith("gap")), 0.01)
            if "hartel" in flags and f == 5 or "maes" in flags and f == 87:
                continue
            a[f] = 1 - (1 - leak) * (1 - a[f]) / 0.99
        return a

    history = {}
    gates_at = gates
    native = rhine.NATIVE
    path = []

    def instrument(cells, faces, *a, **kw):
        if "drag" in flags:
            kw["interfacial"] *= 2
        if "slip" in flags:
            kw["interfacial"] *= 0.5
        if "bed" in flags:
            kw["manning"] *= 0.9
        if "front" in flags:
            kw["dispersion"] *= 0.5
        if "spread" in flags:
            kw["dispersion"] *= 1.5
        if "wide" in flags:
            kw["dispersion"] *= 2
        for m in flags:
            if m.startswith("mix"):
                kw["dispersion"] = float(m[3:])
        b = native(cells, faces, *a, **kw)
        if "flushed" in flags:
            b0 = b

            class Background:
                i = 0

                def __getattr__(self, k):
                    return getattr(b0, k)

                def advance(self, dt, *args):
                    b0.set_dispersion_length(float(history["dispersion"][self.i]))
                    self.i += 1
                    return b0.advance(dt, *args)

            b = Background()
        recovery = next((int(m[4:]) for m in flags if m.startswith("wake")), None)
        if recovery is not None:
            base = kw["dispersion"]
            floor = next((int(m[5:]) for m in flags if m.startswith("floor")), 0)
            start = rhine.gauge(p, rhine.MOUTH)[0][0]
            old = b

            class Tide:
                elapsed = 0.0
                last = 1.0

                def __getattr__(self, k):
                    return getattr(old, k)

                def advance(self, dt, *args):
                    gates = gates_at(start + self.elapsed + dt / 2)
                    through = (
                        max(gates.values())
                        if "either" in flags
                        else min(gates.values())
                    )
                    if through < self.last or not recovery:
                        self.last = through
                    else:
                        self.last = min(through, self.last + dt / (recovery * 3600))
                    self.elapsed += dt
                    old.set_dispersion_length(floor + (base - floor) * self.last)
                    return old.advance(dt, *args)

            b = Tide()
        if not track or p != "pia":
            return b
        picks = [4, 5, 13, 18, 22, 25, 29, 33, 37, 55, 58, 59]
        if len(cells) > 85:
            picks += [75, 84, 85]

        class Recorder:
            def __getattr__(self, k):
                return getattr(b, k)

            def advance(self, *args):
                r = b.advance(*args)
                path.append(
                    np.column_stack(
                        (np.array(b.levels())[:, 0], np.array(b.salinities()) * 554)
                    )[picks].tolist()
                )
                return r

        return Recorder()

    forcing = rhine.forcing

    def upstream(p, t):
        h, fresh, side, gaps, n = forcing(p, t)
        width = next((int(m[5:]) for m in flags if m.startswith("river")), 0)
        if "flushed" in flags:
            series = rhine.interpolate(rhine.gauge(p, rhine.BRB, -250), t, 600)
            window = next((int(m[4:]) * 75 for m in flags if m.startswith("tide")), 150)
            floor = next((int(m[5:]) for m in flags if m.startswith("floor")), 55)
            # Confirm no upstream intrusion over complete tidal cycles.
            # Use first two days as a regime estimate in the spin-up variant.
            clean = series <= 554 * 0.16
            confirmed = (
                np.convolve(clean, np.ones(window), mode="full")[: len(t)] == window
            )
            if "steady" in flags:
                confirmed[:] = np.all(clean[:288])
            if "plume" in flags or "surface" in flags:
                # Require both ends to support a seaward shift. Half-strength
                # marine water (assuming 34 PSU) marks river dominance.
                strength = h[2] if "surface" in flags else h[4]
                limit = 17 if "surface" not in flags else 8.5
                if "steady" in flags:
                    confirmed &= strength[:288].mean() < limit * 554
                else:
                    confirmed &= (
                        np.convolve(strength, np.ones(window) / window, mode="full")[
                            : len(t)
                        ]
                        < limit * 554
                    )
            if "slope" in flags:
                diff = h[1] - h[0]
                limit = 1e-5 * sum(c[-1] for c in rhine.geometry()[0])
                if "steady" in flags:
                    confirmed &= diff[:288].mean() > limit
                else:
                    confirmed &= (
                        np.convolve(diff, np.ones(window) / window, mode="full")[
                            : len(t)
                        ]
                        > limit
                    )
            history["dispersion"] = np.where(confirmed, floor, 440.0)
        if width:
            # Use only the fresh portion of the upstream bridge series.
            # Revert to the low envelope during salt intrusion.
            series = rhine.interpolate(rhine.gauge(p, rhine.BRB, -250), t, 600)
            for i in range(len(series)):
                window = series[max(0, i - width + 1) : i + 1]
                if np.isfinite(window).all() and window.max() <= 0.16 * 554:
                    fresh[i] = window.mean()
        return h, fresh, side, gaps, n

    with (
        patch.object(rhine, "NATIVE", instrument),
        patch.object(rhine, "forcing", upstream),
        patch.object(oude, "source", source),
        patch.object(oude, "apertures", gates),
    ):
        r = oude.run(p, method, track)
    if path:
        save(f"section-{method}-pia", path)
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [v for v in sys.argv[2:] if v not in ("trace", "cut")] or OLD["nl"]:
        r = run(p, method, "cut" in sys.argv)
        print(method, p, [round(x["rmse"]) for x in r["scores"].values()], flush=True)
        save(f"nl_{method}_{p}", r)
