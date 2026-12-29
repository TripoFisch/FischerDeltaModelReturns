"""Independent physical checks of the synthetic shelf and analytic derivatives."""

from dataclasses import replace

import numpy as np
from scipy.integrate import quad

from sv_bench import OPTIONS, PLAIN, Rating, bench_models
from sv_models import Training
from sv_sources import save


def shape(rng, method):
    p = np.log(np.exp(rng.uniform(-2.0, 1.2, 4)))
    if method == "rectangle":
        p[1] = -np.inf
    if method in PLAIN:
        p[3] = -np.inf
    return Rating(method, 10.0, 15.0, 40.0, 50.0 if method in OPTIONS else None, p)


def check(r):
    b, z, _c, f = r.parameters
    shelf = r.crest if r.bench else 1.0
    grid = shelf * np.geomspace(0.005, 55.0, 121)
    a, w = r.section(grid)
    q, d = r.rating(grid, r.bench)
    assert min(q) > 0 and min(a) > 0 and min(d) > 0 and min(w) > 0
    assert np.all(np.diff(q) > 0) and np.all(np.diff(a) > 0) and np.all(np.diff(w) >= 0)
    h = r.solve(q, r.bench)
    integration = []
    for target in (0.3 * shelf, 1.4 * shelf, 4 * shelf):
        # Rebuild storage from width with independent numerical quadrature.
        area = quad(
            lambda y: b + z * y + f * float(y > shelf),
            0.0,
            target,
            points=[shelf] if shelf < target else None,
        )[0]
        integration.append(abs(area / r.section(np.array([target]))[0][0] - 1.0))
    empirical = r.geometry(q * r.flow)
    analytic = np.log(np.column_stack([a * r.area, w * r.width]))
    np.testing.assert_allclose(analytic, empirical, rtol=0.0, atol=1.0e-8)
    # The shelf itself belongs to the dry branch and can have a width jump.
    continuity = 0.0
    if r.bench:
        q0 = r.threshold
        yy = np.exp(r.geometry(q0 * np.array([1.0 - 1.0e-8, 1.0, 1.0 + 1.0e-8])))
        continuity = abs(yy[0, 0] / yy[-1, 0] - 1.0)
        assert abs((yy[-1, 1] - yy[0, 1]) / r.width - f) < 1.0e-5
    # Test full response to parameter changes at constant discharge, away
    # from branch kinks. Compare analytic and two-sided finite differences.
    testq = np.array([0.35, 0.67, 1.6, 4.0]) * r.flow
    _, jac = r.geometry(testq, True)
    delta = 1.0e-5
    errors = []
    for j in range(4):
        diff = np.eye(4)[j] * delta
        num = (
            replace(r, theta=r.theta + diff).geometry(testq)
            - replace(r, theta=r.theta - diff).geometry(testq)
        ) / (2 * delta)
        errors.append(np.max(abs(num - jac[:, :, j])))
    return {
        "inverse": max(abs(h / grid - 1.0)),
        "storage": max(integration),
        "derivative": max(errors),
        "continuity": continuity,
    }


def main():
    rng = np.random.default_rng(292026)
    table = {}
    for method in PLAIN + OPTIONS:
        items = [check(shape(rng, method)) for _ in range(12)]
        out = {k: float(max(m[k] for m in items)) for k in items[0]}
        assert max(out.values()) < 1.0e-6, (method, out)
        table[method] = out
    # Calibration smoke test, on known dimensions but unknown stage.
    q = np.geomspace(1.0, 250.0, 56)
    fitted = {}
    for name in ("strip", "radius", "shallow", "storage", "limited"):
        r = shape(rng, name)
        a, w = np.exp(r.geometry(q)).T
        t = Training(np.arange(len(q)), q, a, w, 100)
        models, _notes = bench_models(t)
        fitted[name] = {
            k: {
                "fitted": m.bench,
                "error": np.sqrt(np.mean((m.geometry(q) - t.y) ** 2)),
            }
            for k, m in models.items()
        }
    save(
        "quadrature",
        {"designs_per_law": 12, "outcomes": table, "self_consistency": fitted},
    )
    print("Worst", max(max(x.values()) for x in table.values()))


if __name__ == "__main__":
    main()
