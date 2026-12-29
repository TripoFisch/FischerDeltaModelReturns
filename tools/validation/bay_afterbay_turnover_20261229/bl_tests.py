"""Stable density ordering, conservation and forecast invariants."""

import numpy as np

from bl_path import estimate
from bl_source import check, save
from bl_thermo import drivers, mix, solve


def tests():
    check("pre")
    low = np.array([[15.0, 17.0, 17.0, 3.0]])
    high = np.array([[16.0, 17.0, 12.0, 2.0]])
    for k in (0, 0.5, 1):
        a, b, flag, err = mix(low, high, 0.25, k)
        np.testing.assert_array_equal(flag, [[False, False, True, False]])
        assert err < 1e-10
        assert a[0, 0] == 15.0 and a[0, 1] == 17.0 and a[0, 3] == 3.0
        np.testing.assert_allclose(a[0, 2] - b[0, 2], 5 * (1 - k))
    met = np.broadcast_to(np.array([22.0, 19.0, 10.0]), (2, 15, 3))
    x = drivers(met)
    inlet = np.array([15.0, 17.0])
    flow = np.array([0.2, 0.1])
    solved = {}
    for mode in ("daily", "cycle", "reverse"):
        for rate in (0.0, 0.5, 1.0):
            u, valid, diagnostic = solve(inlet, inlet, flow, x[mode], "coupled", rate)
            assert valid.all()
            if mode == "daily":
                np.testing.assert_allclose(
                    u, inlet[:, None] + np.zeros_like(u), rtol=0, atol=1e-10
                )
            solved[f"{mode}_{rate}"] = {
                "inversions": diagnostic["inversions"].sum(),
                "budget": diagnostic["max_budget"],
            }
    assert solved["cycle_0.0"]["inversions"] > 0
    t = np.full(2, 17.0)
    f = {k: t for k in ("TFB20", "ORF20", "ORF25", "FTA", "FRA")}
    f.update(
        TAB272=2 * t,
        TAB15=t * 2e6,
        checked_total=t * 4,
        total=np.full((2, 14), 68.0),
        branch=np.full((2, 3, 14), 17.0),
        riffle=np.full((2, 14), 17.0),
        air=np.full((2, 15), 17.0),
        issue=np.arange(2),
    )
    frozen = np.full((2, 15, 3), 17.0)
    forecasts, report = estimate(f, frozen)
    for v in forecasts.values():
        np.testing.assert_allclose(v, f["branch"], atol=1e-10, rtol=0)
    missing = f | {"air": met.mean(-1), "TAB272": t * 0}
    failed, diag = estimate(missing, met)
    assert diag["active"] == 0
    for v in failed.values():
        np.testing.assert_array_equal(v, f["branch"])
    save(
        "synthetic",
        {
            "tests": solved,
            "candidates": len(forecasts),
            "equilibrium": True,
            "missing": True,
            "reference_tolerance": report["reference_maximum"],
        },
    )


if __name__ == "__main__":
    tests()
