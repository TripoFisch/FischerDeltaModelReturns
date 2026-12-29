"""Conservation, equilibrium and no-observation cases use synthetic waters only."""

import numpy as np

from hz_budget import CASES, integrate, start, step
from hz_model import scenarios
from hz_source import check, save


def tests():
    check("pre")
    t = np.array([9.0, 19.0, 15.0, 14.0, 20.0])
    f = np.array([16.0, 17.0, 15.0, 18.0, 21.0])
    flow = np.array([0.2, 0.4, 0.0, 0.1, 2.0])
    a = {}
    for k, params in CASES.items():
        x, z, air = start(t, f, flow, params)
        length = 14

        def held(v, length=length):
            return np.repeat(v[:, None], length, axis=1)

        q = held(flow)
        unchanged, r1, b = integrate((x, z), q, t, held(air), params)
        np.testing.assert_allclose(unchanged, held(f), rtol=0, atol=1e-10)
        warm, r2, _ = integrate((x, z), q, t, held(air + 1), params)
        cool, r3, _ = integrate((x, z), q, t, held(air - 1), params)
        np.testing.assert_allclose(warm + cool, 2 * unchanged, atol=1e-10, rtol=0)
        assert (warm > unchanged).all()
        y, h, r = step(x, z, np.zeros_like(t), t, air, params, 0.125, 0.0)
        assert abs(r).max() < 1e-9
        if params[1] > 0:
            assert (abs(y - h) <= abs(x - z) + 1e-12).all()
        a[k] = {
            "equilibrium": abs(unchanged - held(f)).max(),
            "conservation": max(r1, r2, r3),
            "overshoot": b,
        }
    # Water at 10 C approaching a known asymptote of 20 C.
    t = np.array([10.0])
    q = np.array([0.4])
    x = t[:, None]
    exact = 20 - 10 * np.exp(-0.6)
    errors = []
    for n in (1, 4, 8, 32, 128):
        z = x.copy()
        for _ in range(n):
            z, _, _ = step(z, z, q, 2 * t, 2 * t, CASES["one"], 1 / n)
        errors.append(abs(z[0, 0] - exact))
    assert (np.diff(errors) < 0).all() and errors[-1] < 0.01
    # Water volume and temperature perturbations relative to the mixed arm.
    v = np.zeros(3) + 17.0
    f = {k: v for k in ("TFB20", "ORF20", "ORF25", "FTA", "FRA")}
    f.update(
        TAB272=v * 2,
        TAB15=v * 2e6,
        checked_total=v * 4,
        total=np.full((3, 14), 68.0),
        branch=np.full((3, 3, 14), 17.0),
        air=np.full((3, 15), 17.0),
        riffle=np.full((3, 14), 17.0),
    )
    methods, c = scenarios(f)
    for m in methods.values():
        np.testing.assert_allclose(m, 17.0, atol=1e-10, rtol=0)
    for k in ("TAB272", "TAB15", "ORF25"):
        methods, c = scenarios(f | {k: v * 0})
        assert c["admissible"] == 0
        for method in methods.values():
            np.testing.assert_array_equal(method, f["branch"])
    save(
        "checks",
        {
            "scenarios": len(methods),
            "solutions": a,
            "analytical_error": errors,
            "zero_release_and_invalid": True,
            "stationary_mixed": True,
        },
    )
    print(len(methods), "fixed candidates", errors)


if __name__ == "__main__":
    tests()
