"""Sensitivity of the downstream storm estimates to wind stress, fetch and flood depth."""

from unittest.mock import patch

import numpy as np
import storm
from storm import WIND, interpolate, raw, stamp
from surge import KB, SA, continuation, inputs, level, run, save


def forcing(sea, variable_depth):
    def setup(key, legs, t):
        # Large and Pond as limited in the HEC-RAS wind stress formulation.
        a, u, d = np.array(
            [
                (stamp(r["t"]), float(r["s"]), np.deg2rad(float(r["d"])))
                for r in raw(key + WIND)["data"]
                if r["s"] and r["d"]
            ]
        ).T
        cd = 0.001 * np.clip(0.49 + 0.065 * u, 0.75, 2.64)
        z = np.interp(a, *np.asarray(sea).T) if variable_depth else np.zeros(len(a))
        out = np.zeros(len(a))
        for leg in legs:
            h = np.maximum(1.0, leg["depth"] + z)
            force = (
                -1.225
                * cd
                * u**2
                * (leg["dx"] * np.sin(d) + leg["dy"] * np.cos(d))
                / (1025 * 9.81 * h)
            )
            time = leg["travel"] * np.sqrt(leg["depth"] / h)
            state = 0.0
            for i in range(1, len(a)):
                state += (1 - np.exp(-(a[i] - a[i - 1]) / time[i])) * (force[i] - state)
                out[i] += state
        return interpolate(list(zip(a, out)), t, 1800)

    return setup


def smooth(frozen):
    # Use an asymmetric half wave returning monotonically to the unchanged
    # post-crest tail, avoiding a flat interval at the last measured level.
    t, z = np.asarray(continuation(frozen, "wave")).T.copy()
    a, y = np.asarray(frozen).T
    stop, last = level("sandy", "8531680")[-1]
    peak = z.argmax()
    cross = next(i for i in range(peak + 1, len(y)) if y[i] <= last)
    end = np.interp(
        last, y[cross - 1 : cross + 1][::-1], a[cross - 1 : cross + 1][::-1]
    )
    frac = (t[peak:cross] - t[peak]) / (end - t[peak])
    z[peak:cross] = last + (z[peak] - last) * np.cos(0.5 * np.pi * frac)
    assert t[peak] > stop
    return list(zip(t, z))


def main():
    base, frozen = inputs()
    out = {}
    for key, method in [
        ("sandy", "wave"),
        ("sandy", "smooth"),
        ("dec", "observed"),
        ("jan", "observed"),
    ]:
        sea = (
            (smooth(frozen) if method == "smooth" else continuation(frozen, "wave"))
            if key == "sandy"
            else level(key, "8531680")
        )
        t, z, _ = run(base, key, sea)
        result = out[key + "_" + method] = {}
        for site in [SA, KB] if key == "sandy" else [KB]:
            r = result[site] = {}
            for kind in ("fixed", "wind", "depth"):
                calc = storm.wind if kind == "fixed" else forcing(sea, kind == "depth")
                with patch.object(storm, "wind", calc):
                    x = r[kind] = storm.compare(base, key, site, t, z[site], True)
                print(
                    key,
                    method,
                    site,
                    kind,
                    round(x["wind"]["rmse"], 4),
                    x["wind"].get("delta_m"),
                    x["wind"].get("lag_min"),
                    x.get("peak_only"),
                    flush=True,
                )
        save("shore", out)


if __name__ == "__main__":
    main()
