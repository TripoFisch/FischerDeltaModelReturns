"""Synthetic and archived geometry tests before any field-flow score."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
from flume_geometry import shape
from flume_newcastle import SITES, parsed

from lt_momentum import METHODS, VARIABLE, response
from lt_profiles import LAB, grid, laboratory, levels, make_grid, profile
from lt_sources import save


def symmetric(x):
    reflected = x.xy[::-1] * [-1, 1]
    return replace(
        x,
        xy=reflected,
        main=-x.main[::-1],
        limits=-x.limits[::-1],
        zones=-x.zones[::-1],
    )


def classic():
    # The three compartments have widths 1, 2 and 3. Wet only the
    # first and last at h=0.25. One lower wall belongs to each.
    p = laboratory(
        "islands",
        [[0, 1], [0, 0], [1, 0], [1, 0.5], [3, 0.5], [3, 0], [6, 0], [6, 1]],
        [0.0, 1.0],
        0.001,
    )
    h = np.array([0.25, 0.5, 0.5000001, 0.8])
    w = make_grid(p).wet(h, True)
    a = make_grid(p).wet(h, False)
    whole = a.spaces.tolist()
    np.testing.assert_allclose(w.spaces, [0.25, 0.5, 2.0000006, 3.8])
    np.testing.assert_allclose(w.lengths, [1.0, 1.0, 6.0, 6.0])
    np.testing.assert_allclose(w.widths, [1.5, 2.0, 8.0000002, 8.6])
    np.testing.assert_allclose(a.spaces, [1.0, 2.0, 2.0000006, 3.8])
    np.testing.assert_allclose(a.lengths, [4.0, 4.0, 6.0, 6.0])
    np.testing.assert_allclose(a.widths, [5.0, 6.0, 8.0000002, 8.6])
    # A disconnected valley with no continuous path to the channel
    # must not alter the core solution at lower stage.
    for kind in VARIABLE:
        u = response(w, [0.011, 0.012, 0.02], 0.001, kind)
        v = response(a, [0.011, 0.012, 0.02], 0.001, kind)
        np.testing.assert_allclose(
            u.discharge[:2], v.discharge[:2] * v.fraction[:2], rtol=1.0e-8
        )
    # Uniform depth. With no artificial side wall, the Manning discharge
    # follows exactly. A roughness change forces lateral stress but
    # cannot distinguish U and D*U where D is spatially constant.
    strip = laboratory("flat", [[0, 0], [2, 0]], [0.5, 1.5], 0.0003)
    h = np.array([0.01, 0.05, 0.1, 0.7])
    a = make_grid(strip).wet(h)
    for method in METHODS:
        r = response(a, [0.011] * 3, strip.slope, method, 0.01)
        np.testing.assert_allclose(
            r.discharge,
            2 * h ** (5.0 / 3.0) * np.sqrt(strip.slope) / 0.011,
            rtol=1.0e-8,
        )
    n = [0.016, 0.01, 0.021]
    u = response(a, n, strip.slope, "velocity")
    q = response(a, n, strip.slope, "discharge")
    np.testing.assert_allclose(u.u, q.u, rtol=1.0e-8)
    return {
        "island_connected": w.spaces.tolist(),
        "island_all": whole,
        "uniform_velocity_discharge_max": np.max(abs(u.u - q.u)),
    }


def invariants():
    result = {}
    for k in LAB:
        sec = parsed()[k].sec if k in SITES else shape(k)
        x = profile(k)
        h, _ = levels(k)
        wet = grid(k).wet(h)
        old = sec.wet(h)
        area, width = old.totals()
        a, b, p = wet.spaces, wet.lengths, wet.widths

        def peak(u, v):
            return np.max(abs(u - v))

        diffs = {
            "area": peak(a, area),
            "width": peak(b, width),
            "perimeter": peak(p, old.perimeter.sum(axis=1)),
        }
        assert max(diffs.values()) < 1.0e-9
        backward = make_grid(symmetric(x)).wet(h)
        shifted = replace(x, xy=x.xy + [0, 2.0])
        moved = make_grid(shifted).wet(h + 2.0)
        detail = {}
        for way in METHODS:
            n = [0.026, 0.011, 0.017]
            r = response(wet, n, x.slope, way, 0.01)
            z = response(backward, n[::-1], x.slope, way, 0.01)
            m = response(moved, n, x.slope, way, 0.01)
            err = np.max(abs(z.discharge / r.discharge - 1))
            offset = np.max(abs(m.discharge / r.discharge - 1))
            assert max(err, offset) < 1.0e-7
            assert np.all((r.fraction >= -1.0e-9) & (r.fraction <= 1.0 + 1.0e-9))
            assert np.min(r.u) > 0.0 and r.momentum.max() < 1.0e-7
            detail[way] = {
                "max_residual": r.momentum.max(),
                "mirror": err,
                "datum": offset,
                "steps": r.iterations,
                "negative_faces": int((r.forming > 1.0e-12).sum()),
                "negative_net": int((r.net_power < -1.0e-12).sum()),
            }
        result[k] = {"rows": len(h), "geometry": diffs, "balance": detail}
    return result


if __name__ == "__main__":
    tests = classic()
    trials = invariants()
    save("invariants", {"synthetic": tests, "development": trials})
    print(tests, len(trials))
