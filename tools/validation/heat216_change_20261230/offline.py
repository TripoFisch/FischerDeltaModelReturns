"""Offline thermal-memory weighting with explicit common clocks and missing receipts.

Use this module alongside terms.py, thermal_point.py and paired_point.py. It
accepts complete scenario inputs. It never silently fills short weather windows
or missing thermometer histories. Unknown receipt dates require explicit
historical mode. All estimates remain research-only.
"""

from dataclasses import dataclass

import numpy as np
from terms import prepare, retained
from thermal_point import Unsupported


@dataclass(frozen=True)
class Offline:
    temperature_c: np.ndarray
    matched_water_c: np.ndarray
    weight_original: np.ndarray
    clock_s: np.ndarray
    missing_receipts: tuple[str, ...]
    issued: bool = False


def mix(z, w):
    """Weight the two measurement estimates and the water controls identically."""
    if (
        w.shape != z.paired.shape
        or not np.isfinite(w).all()
        or min(w) < 0
        or max(w) > 1
    ):
        raise Unsupported("Weight is missing or outside the unit interval")
    local = z.original
    temperature = w * local.forecast + (1 - w) * z.paired
    matched = w * local.water + (1 - w) * z.matched
    return temperature, matched


def calculate(original, regional, difference, *, allow_unverified_archive=False):
    """Test whether weight on the original driver should decay with heat exposure."""
    z = prepare(
        original,
        regional,
        difference,
        allow_unverified_archive=allow_unverified_archive,
    )
    w = retained(z.original.cost)
    temperature, water = mix(z, w)
    # prepare has already checked each scenario, including matching source, donor
    # and receipt clocks. Preserve missing receipt evidence in retrospective mode.
    missing = []
    if original.clock.input_received is None:
        missing.append("model and atmosphere")
    if original.clock.thermometer_received is None:
        missing.append("local temperature")
    for q in original.sources:
        if q.channel != original.reach.channel and q.received is None:
            missing.append("donor " + str(q.channel))
    return Offline(
        temperature, water, w, original.reach.clock_s[-len(w) :], tuple(missing)
    )
