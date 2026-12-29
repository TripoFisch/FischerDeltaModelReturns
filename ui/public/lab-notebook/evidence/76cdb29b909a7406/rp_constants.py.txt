"""Test conventional constants and two first-half estimates on a fixed section."""

import numpy as np

from rp_data import rows
from rp_sources import save


def estimates(t):
    z = t.s / t.us**2
    a = np.c_[z, np.ones_like(z)]
    c = np.linalg.lstsq(a, 1.0 / t.r, rcond=None)[0]
    median = np.median(2.0 / (1.0 / t.r - 9.81 * z))
    return [(9.81, float(median)), (c[0], 2.0 / c[1])]


def result(t, g, w):
    width = 2.0 / (1.0 / t.r - g * t.s / t.us**2)
    delta = abs(width / w - 1.0)
    return {
        "n": len(t),
        "g": g,
        "width_m": w,
        "inferred_width_m": [min(width), max(width)],
        "within": int((delta < 1.0e-6).sum()),
        "maximum_difference": max(delta),
    }


if __name__ == "__main__":
    data = rows()["steep"]
    choices = [(g, 1.5) for g in (9.8, 9.80665, 9.81, 9.806)]
    out = {
        "fixed": [result(data, *c) for c in choices],
        "hold": [
            result(data.take(slice(12, None)), *c)
            for c in estimates(data.take(slice(12)))
        ],
    }
    save("constants", out)
    for r in out["fixed"] + out["hold"]:
        print(
            f"{r['g']:.7f} {r['width_m']:.7f} {r['within']}/{r['n']} {r['maximum_difference']:.6g}"
        )
