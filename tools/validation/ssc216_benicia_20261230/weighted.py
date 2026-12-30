"""Two-layer horizontal flux sensitivity, using the same frozen wake calculation."""

import sys
from pathlib import Path

import numpy as np
import propagate

LOWER_SHARE = {
    "seventh": 1 / (1 + (71 / 19) ** (1 / 7)),
    "linear": 19 / 90,
    "toponly": 0.0,
}


def pair_flux(base, values, flow):
    if (
        values.shape != (len(base), 2)
        or not np.isfinite(values).all()
        or values.min() < 0
    ):
        raise ValueError("Unsupported depth series")
    out = {}
    for key, lower in LOWER_SHARE.items():
        y = values @ np.array([1 - lower, lower])
        if np.any((y < values.min(axis=1) - 1e-10) | (y > values.max(axis=1) + 1e-10)):
            raise ValueError("Extrapolated concentration")
        out[key] = np.where(flow > 0, y, base)
    return out


if __name__ == "__main__":
    propagate.run(*map(Path, sys.argv[1:4]), sys.argv[4], alternative=pair_flux)
