"""Represent a buoyant pool skin while routing the known bulk energy."""

from math import exp

import numpy as np
import pondflux
from fdmr_plugins.river_routing import heat
from fdmr_plugins.stratification import density
from pondmemory import outward, remove
from ponds import surface

MODES = ("pondlayers", "stilllayer", "deeplayer")


def redistribute(stored, old, new):
    """Mix out anomalies when either host layer vanishes or is entrained."""
    f = np.ones_like(stored)
    for before, after in zip(old, new, strict=True):
        f = np.minimum(
            f, np.divide(after, before, out=np.zeros_like(stored), where=before > 0)
        )
    if np.any(f < 0):
        raise ValueError("Negative layer volume")
    return f * stored


def mix(upper, lower, a, b, attenuation):
    valid = (a > 0) & (b > 0)
    dentop = density(0.0, upper)
    denbed = density(0.0, lower)
    invert = (dentop > denbed) & valid
    # Internal energy above the homogeneous reference in degree cubic metres.
    # The lower layer has the opposite anomaly. Removing both conserves heat.
    capacity = a * b / (a + b)
    add = np.where(valid & ~invert, attenuation * capacity * (upper - lower), 0.0)
    return add, int(np.sum(invert)), int(np.sum(valid))


def prepare(air, cfg, g, w, sections, clock, at, mode):
    assert mode in MODES
    wet, _ = surface(g, w)
    attenuation = 1.0 if mode == "stilllayer" else exp(-g.dt / (3600 * 12.42))
    depth = 2.0 if mode == "deeplayer" else 1.0
    anomaly = np.zeros(g.net.pools)
    count = remix = deep = 0
    maximum = 0.0
    top_max = low_max = -np.inf
    top_min = low_min = np.inf

    def layers(i):
        volume = w.pool_volume[i].astype(float)
        a = np.minimum(volume, wet[i] * depth)
        return a, volume - a

    def compute(i, temp):
        nonlocal count, remix, deep, maximum, top_max, low_max, top_min, low_min
        assert i == at + count + 1
        count += 1
        old = layers(i - 1)
        a, b = layers(i)
        v0 = old[0] + old[1]
        out = outward(g, w, i)
        surviving, _ = remove(anomaly, v0, out, g.dt)
        adjusted = [v * (1.0 - out * g.dt / v0) for v in old]
        heat_pair = redistribute(surviving, adjusted, (a, b))
        assert np.all(a > 0) and np.all(b >= 0) and np.all(heat_pair[b == 0] == 0.0)
        top = temp + heat_pair / a
        bed = temp - np.divide(heat_pair, b, out=np.zeros_like(b), where=b > 0)
        flux = air.flux(i, top)
        gain = flux * g.dt * wet[i] / heat.RHO_CP
        next_top = top + gain / a
        anomaly[:], inversions, active = mix(next_top, bed, a, b, attenuation)
        remix += inversions
        deep += active
        top_min = min(top_min, float(top.min()), float(next_top.min()))
        top_max = max(top_max, float(top.max()), float(next_top.max()))
        low_min = min(low_min, float(bed.min()))
        low_max = max(low_max, float(bed.max()))
        if not (-2 <= min(top_min, low_min) <= max(top_max, low_max) <= 45):
            raise ValueError("Layer temperature outside physical range")
        maximum = max(
            maximum, float(np.max(np.where(b > 0, np.abs(next_top - bed), 0.0)))
        )
        before = temp * (a + b)
        after = a * next_top + b * bed
        if not np.all(
            abs(after - before - gain) <= 1e-11 * np.maximum(1.0, abs(before))
        ):
            raise ValueError("Paired heat anomaly does not close")
        return flux

    air, basic = pondflux.prepare(
        air, cfg, g, w, sections, clock, at, "pondflux", compute
    )

    def summary():
        info = basic()
        assert info["peak_substeps"] == 1 and count == info["steps"]
        info["layers"] = {
            "convective": remix,
            "stratifiable": deep,
            "peak_contrast_C": maximum,
            "depth_m": depth,
            "decay": attenuation,
            "upper_C": [top_min, top_max],
            "lower_C": [low_min, low_max],
        }
        return info

    return air, summary
