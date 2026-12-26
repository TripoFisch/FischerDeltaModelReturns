"""Continuously varying estuarine dispersion under river flushing."""

import sys
from unittest.mock import patch

import reopen
from support import save

from period14 import OLD, source

CONTROL = "loop-mid-lower-gates-flushed-plume-steady"
LOOP = "loop-mid-lower-gates"


import numpy as np
import rhine
import wedge


def response(h, method):
    # Depth of marine intrusion tracks the density contrast at the
    # seaward boundary. Average over M2 cycles to remove flood/ebb alias.
    scheme, nt, low, high = method.split("-")
    low, high = float(low), float(high)
    n = round(float(nt) * 12.42 * 6)
    x = np.asarray(h[4]) / 554
    if scheme == "column":
        x = np.mean(h[2:5], axis=0) / 554
    if scheme == "skin":
        x = h[2] / 554
    if scheme == "lower":
        x = h[3] / 554
    assert np.isfinite(x).all() and 0 < low < high and n > 0
    acc = np.r_[0, np.cumsum(x)]
    t = np.arange(1, len(x) + 1)
    start = np.maximum(t - n, 0)
    mean = (acc[t] - acc[start]) / (t - start)
    # Short windows see single tidal extremes. Initialise at the marine
    # value until the first complete cycle is available.
    if scheme == "plume":
        mean[: min(n, 75) - 1] = 34.0
    elif scheme in (
        "cycle",
        "return",
        "intrusion",
        "relax",
        "column",
        "skin",
        "lower",
    ) or scheme.startswith(("stir", "prism", "head")):
        # Warm start over complete tides where possible before the scoring interval.
        count = min(288, n)
        mean[:count] = mean[count - 1]
    else:
        raise ValueError(scheme)
    frac = np.clip((mean - low) / (high - low), 0.0, 1.0)
    rate = frac**2 * (3.0 - 2.0 * frac)
    if scheme in ("return", "intrusion", "relax"):
        # A large saline excursion does not refill the estuary in one
        # tide. Track the remaining shortfall after O(1) transit times.
        days = {"return": 2, "intrusion": 4, "relax": 1}[scheme]
        discount = np.exp(-1 / (144 * days))
        for j in range(1, len(rate)):
            rate[j] -= discount * max(0, rate[j] - rate[j - 1])
    if scheme.startswith("prism"):
        # The available marine volume includes water exchanged over the
        # previous spring-to-neap half cycle. Retain this history during
        # refill, so a returning salty tide doesn't erase the deficit.
        steps = round(12.42 * 6 * float(scheme[5:]))
        cum = np.r_[0, np.cumsum(rate)]
        prev = np.maximum(0, t - steps)
        rate *= np.clip((cum[t] - cum[prev]) / (t - prev), 0.0, 1.0)
    if scheme.startswith("head"):
        d = np.r_[0.0, np.cumsum(h[1] - h[0])]
        head = (d[t] - d[start]) / (t - start)
        head[:count] = head[count - 1]
        # Freshening can also result from the tide. Require a sustained
        # river head before using the fully flushed mixing length.
        r = np.clip((head - float(scheme[4:]) * 0.01) / 0.1, 0.0, 1.0)
        rate = 1 - (1 - rate) * r * r * (3.0 - 2.0 * r)
    return mean, 55.0 + 385.0 * rate


def run(p, method):
    native = rhine.NATIVE
    forcing = rhine.forcing
    table = {}

    def observe(p, t):
        v = forcing(p, t)
        if method != "current":
            table["salinity"], table["length"] = response(v[0], method)
        return v

    def build(*args, **kw):
        b = native(*args, **kw)
        if method == "current":
            return b

        class Boundary:
            i = 0

            def __getattr__(self, k):
                return getattr(b, k)

            def advance(self, dt, *args):
                b.set_dispersion_length(float(table["length"][self.i]))
                self.i += 1
                table["steps"] = self.i
                return b.advance(dt, *args)

        return Boundary()

    turbulent = wedge.turbulent_transfer

    def mix(block, incident, dt, diag):
        if method.startswith("stir"):
            # Highest extra shear production in the brackish transition,
            # negligible in persistently marine or strongly flushed flow.
            step = table["steps"] - 1
            low, high = map(float, method.split("-")[2:])
            sal = table["salinity"][step]
            x = np.clip((sal - low) / (high - low), 0.0, 1.0)
            peak = int(method.split("-")[0][4:]) / 100.0
            dt *= 1 + (peak - 1) * 16 * x * x * (1 - x) * (1 - x)
        return turbulent(block, incident, dt, diag)

    with (
        patch.object(wedge, "turbulent_transfer", mix),
        patch.object(reopen, "source", source),
        patch.object(rhine, "NATIVE", build),
        patch.object(rhine, "forcing", observe),
    ):
        r = reopen.run(p, CONTROL if method == "current" else LOOP)
    if table:
        n = table.pop("steps")
        assert n == 1440
        r["transition"] = {
            k: [round(float(x), 6) for x in v[:n]] for k, v in table.items()
        }
    r["trial"] = method
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [s for s in sys.argv[2:] if s != "trace"] or OLD["nl"]:
        r = run(p, method)
        if "trace" not in sys.argv:
            r.pop("transition", None)
        save(f"nl_{method}_{p}", r)
