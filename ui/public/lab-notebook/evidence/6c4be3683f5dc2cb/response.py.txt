"""Immutable channel replays with 80 hours of pre-launch velocity history."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from corridor import datum, forcing, propagate
from forecast_strait import STORE
from inland import DAYS
from reliability import uncertainty
from river import SITES
from sequence import custom, ramp
from support_strait import dump

ROUTES = ("extended", "both", "deep")
DOMAINS = (*ROUTES, *[x + "Pressure" for x in ROUTES])


def run():
    earlier = json.loads(Path("dwr-fixed.json").read_bytes())
    drivers = json.loads(Path("inland-drivers.json").read_bytes())
    for key in earlier:
        if key not in drivers:
            drivers[key] = earlier[key]
    study = {}
    for d, row in drivers.items():
        qs, qj = [row[s]["mean_m3_s"] for s in SITES]
        seasonal = d in DAYS
        hours = 336 if seasonal else 48
        wave, w = ramp(forcing(d, hours, 144)[1], 24)
        z = wave[::2]
        weight = w[2::2]
        if seasonal:
            x, _ = uncertainty(d)
            add = np.interp(
                np.arange(336 * 4 + 1) / 4,
                np.arange(337),
                np.r_[0, x["exponential"][:, 0]],
            )
            delta = np.r_[np.zeros(120 * 4), add]
        out = {}
        study[d] = {}
        for key in DOMAINS if seasonal else ROUTES:
            tag = key.removesuffix("Pressure")
            grid = custom("both", True) if tag == "deep" else custom(tag)
            trace = []
            try:
                signal = z + delta if key.endswith("Pressure") else z
                port, audit = propagate(
                    signal, qs, qj, tag, 900, grid, 120, weight, trace, 80
                )
                raw = np.array(trace)
                assert raw.shape == ((80 + hours) * 4 + 1, 3)
                np.testing.assert_allclose(
                    port, raw[324::4, 1] + datum("9414290")[1] - datum("9415144")[0]
                )
                if tag != "deep" and seasonal:
                    with np.load(STORE / f"inland-{d}.npz") as existing:
                        np.testing.assert_allclose(raw[320:], existing[key], atol=1e-10)
                if key.endswith("Pressure"):
                    np.testing.assert_allclose(raw[:321], out[tag][:321], atol=1e-10)
                out[key] = raw
                study[d][key] = audit
            except (ValueError, RuntimeError) as e:
                study[d][key] = {"failed": str(e)}
        print(d, len(out), flush=True)
        np.savez_compressed(STORE / f"response-{d}.npz", **out)
    dump("response-audit", study)


if __name__ == "__main__":
    run()
