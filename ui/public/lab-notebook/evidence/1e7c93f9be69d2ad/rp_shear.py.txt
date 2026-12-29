"""Check a geometric explanation of the inconsistent velocity column."""

import numpy as np

from rp_data import G, rows
from rp_sources import save


def check(v, b):
    h = v.us**2 / (G * v.s)
    r = b * h / (b + 2 * h)
    ratio = v.u_us / (v.u / np.sqrt(G * v.r * v.s))
    # If depth and radius differ only by roundoff, sidewall width is unresolved.
    ok = (h - v.r) > 1.0e-9
    width = 2 * h[ok] * v.r[ok] / (h[ok] - v.r[ok])
    delta = abs(width / b - 1)
    return {
        "n": len(v),
        "chosen_width_m": b,
        "unresolved": int((~ok).sum()),
        "depth_range_m": [min(h), max(h)],
        "slope_range": [min(v.s), max(v.s)],
        "relative_reported_ratio_error": max(abs(ratio - 1)),
        "maximum_radius_difference_m": max(abs(r - v.r)),
        "recovered_width_m": [min(width), max(width)] if len(width) else None,
        "compatible": int((delta < 1.0e-6).sum()),
    }


if __name__ == "__main__":
    data = rows()
    results = {
        key: check(data[key], width)
        for key, width in (("lab", 0.8), ("steep", 1.5), ("mixed", 1.5))
    }
    save("shear", results)
    print(results["steep"])
    print([v["unresolved"] for v in results.values()])
