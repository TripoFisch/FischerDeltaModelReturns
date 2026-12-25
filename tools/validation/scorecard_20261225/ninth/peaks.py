"""Simulate salt intrusion with the measured profile and the existing tide clock."""

import sys
from unittest.mock import patch

import front
import intrusion
import numpy as np
import phase
import rhine
from support import save

import lateral
from windows import OLD, source

PRIOR = "city-means-unequal-side-branch-layer-local"


def run(p, method):
    native = rhine.NATIVE
    flags = method.split("-")
    import wedge

    mix = wedge.turbulent_transfer

    def stir(block, incident, dt, diag):
        # A comparison using the hydraulic radius of the whole channel for
        # the ratio of friction velocity to RMS speed in the diffusivity.
        if "friction" in flags:
            np.array(block.areas())
            z = np.array(block.levels())
            speed_ratio = (
                0.028 * np.sqrt(9.81) / np.maximum(z[:, 0] - z[:, -1], 0.1) ** (1 / 6)
            )
            dt = dt * (speed_ratio / 0.05)[:, None].ravel()
        return mix(block, incident, dt, diag)

    def build(cells, faces, *args, **kw):
        if "narrow" in flags:
            kw["dispersion"] = 110.0
        if "mid" in flags:
            kw["dispersion"] = 330.0
        if "wide" in flags:
            kw["dispersion"] = 440.0
        if "shear" in flags:
            kw["interfacial"] = kw["interfacial"] / 2
        if "couple" in flags:
            kw["interfacial"] *= 2
        if "drag" in flags:
            kw["manning"] = 0.025
        if "deep" in flags:
            kw["manning"] = np.sqrt(0.0025 / 9.81) * np.median(
                [-c[0][0] for c in cells[: len(rhine.geometry()[0])]]
            ) ** (1 / 6)
        if "buoyant" in flags:
            kw["entrainment"] = 0.0
        b = native(cells, faces, *args, **kw)
        if "brake" in flags:
            b.set_ri_braked_exchange(True)
        return b

    profile = front.profile

    def bounded(section, eta, salt, limit, taper):
        if not ("slope" in flags or "short" in flags or "curve" in flags):
            return profile(section, eta, salt, limit, taper)
        flat = profile(section, eta, salt, limit, False)
        extended = profile(section, eta, salt, limit, True)
        # Only continue a supported seaward salinity gradient. Limit its
        # slope by the neighbouring measured interval (minmod) or use the
        # harmonic mean (curvature test). Don't extrapolate an inversion.
        high = (salt[1] - salt[0]) / 2
        low = (salt[2] - salt[1]) / 4.5
        if "short" in flags:
            fraction = 0.5
        elif min(high, low) <= 0:
            fraction = 0.0
        elif "curve" in flags:
            fraction = 2 * high / (high + low)
        else:
            fraction = min(high, low) / low
        flat[2] = max(flat[2], min(limit, flat[2] + fraction * (extended[2] - flat[2])))
        return flat

    key = PRIOR if method != "base" else method
    if "taper" in flags:
        key = key.replace("means", "inlet")
    apply = (
        lateral.make_apply(flags)
        if set(flags) & {"breadth", "density", "quadrature", "cross", "fraction"}
        else intrusion.Intrusion.apply
    )
    with (
        patch.object(front, "profile", bounded),
        patch.object(wedge, "turbulent_transfer", stir),
        patch.object(intrusion.Intrusion, "apply", apply),
        patch.object(phase, "source", source),
        patch.object(rhine, "NATIVE", build),
        patch.object(sys, "argv", ["peaks", "trace"]),
    ):
        r = phase.run(p, key)
    r["trial"] = method
    if "trace" not in sys.argv and method != "current":
        r.pop("trace", None)
    return r


if __name__ == "__main__":
    method = sys.argv[1]
    for p in [x for x in sys.argv[2:] if x != "trace"] or OLD["nl"]:
        r = run(p, method)
        print(
            method,
            p,
            [round(x["rmse"]) for x in r["scores"].values()],
            round(np.mean(front.timing(r))) if "tides" in r else None,
            flush=True,
        )
        save(f"nl_{method}_{p}", r)
