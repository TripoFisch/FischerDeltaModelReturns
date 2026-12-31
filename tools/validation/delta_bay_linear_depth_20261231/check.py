"""Algebra and archive checks independent of private forecast inputs."""

import itertools
import json
import math
from pathlib import Path

import numpy as np
from bernstein import coefficients
from control_volumes import basis, fit, moments
from recover import weights


def check_hull():
    rng = np.random.default_rng(225)
    locations = rng.dirichlet([1.0, 1.0, 1.0], size=40)
    locations = np.vstack((locations, np.eye(3), 0.5 * (1.0 - np.eye(3))))
    for n in (8, 16, 32):
        x, u, v, r = coefficients(n)
        powers = np.rint(n * x).astype(int)
        multi = np.array(
            [math.factorial(n) / math.prod(math.factorial(k) for k in p) for p in powers]
        )
        z = multi * np.prod(locations[:, None, :] ** powers, axis=2)
        assert (z >= 0).all()
        np.testing.assert_allclose(z.sum(1), 1.0, atol=2e-13)
        a = locations
        b = np.roll(a, -1, axis=1)
        for actual, goal in (
            (x, a),
            (u, 4 * a * b * (a - b)),
            (v, 16 * a * b * (a - b) ** 2),
            (r, 27 * a.prod(1)),
        ):
            np.testing.assert_allclose(z @ actual, goal, rtol=1e-12, atol=1e-13)


def check_quadrature():
    a = np.array([7.0, 2.0, 1.0, 2.0, -3.0, 0.0, -0.1])
    b = np.array([1.0, 2.0, 7.0, -3.0, 2.0, 1.0, -0.2])
    x, y = weights(a, b)
    for k, (h, j) in enumerate(zip(a, b, strict=True)):
        # Antiderivative of the exact product on the wet intersection.
        p = np.polynomial.polynomial
        cuts = [0.0, 1.0]
        if h * j < 0:
            cuts.insert(1, h / (h - j))
        for direction, target in (([1.0, -1.0], x[k]), ([0.0, 1.0], y[k])):
            f = p.polyint(p.polymul([h, j - h], direction))
            z = sum(
                p.polyval(e, f) - p.polyval(s, f)
                for s, e in itertools.pairwise(cuts)
                if h + 0.5 * (s + e) * (j - h) > 0
            )
            np.testing.assert_allclose(target, z, atol=1e-13)
    a, b = a[:3], b[:3]
    du = np.array([-0.1, 0.06, 0.02])
    dv = np.array([0.05, -0.06, -0.01])
    c, q = fit(moments(a, b, du, dv))
    u, w = np.polynomial.legendre.leggauss(9)
    for k in (0, 0.5):
        error = np.zeros_like(a)
        for t, v in zip(k + 0.25 * (1 + u), w / 4, strict=True):
            f, g = basis(t)
            error += v * ((1 - t) * a + t * b) * ((1 - t) * du + t * dv + f * c + g * q)
        np.testing.assert_allclose(error, 0.0, atol=1e-8)
    null = np.zeros_like(a)
    for t, v in zip((u + 1) / 2, w / 2, strict=True):
        f, g = basis(t)
        null += v * ((1 - t) * a + t * b) * (f - g * (a - b) / (4 * (a + b)))
    np.testing.assert_allclose(null, 0.0, atol=1e-14)


def check_reports():
    def get(name):
        return json.loads(Path(__file__).with_name(name + ".json").read_bytes())

    s = get("signed")
    assert s["hours"] == 336 and len({r["id"] for r in s["channels"]}) == 25
    assert sum(r["edges"] for r in s["channels"]) == 36
    summary = s["summary"]
    for mode in ("midpoint", "integral"):
        for k, v in summary[mode].items():
            values = [c[mode][k] for c in s["channels"]]
            np.testing.assert_allclose(
                sum(r["mean"] for r in values), v["sum_over_mouths"]["mean"], atol=1e-10
            )
            np.testing.assert_allclose(
                math.sqrt(np.mean([r["rms"] ** 2 for r in values])),
                v["per_mouth"]["rms"],
                atol=1e-10,
            )
        assert summary[mode]["increment_profile"]["per_mouth"]["rms"] < 0.00002
    assert summary["integral"]["reference"]["sum_over_mouths"]["rms"] > 100
    assert summary["midpoint"]["reference"]["sum_over_mouths"]["rms"] < 2
    assert not any(r["readback"]["passed"] for r in get("results")["methods"].values())
    assert not get("profiles")["relax"]["methods"]["hybrid"]["relaxed_only_pass"]
    assert not get("halves")["halves"]["methods"]["hybrid"]["half_volume_pass"]
    assert not get("tangents")["tangential"]["methods"]["hybrid"]["half_volume_pass"]
    actual = get("ports")["open"]["methods"]
    assert actual["delivered"]["failed_budget_hours"] == 313
    d = actual["hybrid"]
    assert d["half_volume_pass"] and not d["both_budget_and_state_pass"]
    assert d["limiter"]["bay"]["added_reversals"] == 2
    for k in ("bay", "coast"):
        a = d["limiter"][k]
        assert d[k]["integrated_energy_ratio"] <= 1.01 and d[k]["wall_speed_m_s"] < 1e-7
        assert a["max_half_residual_m3_s"] < 1e-5 and a["max_affected_hour_ratio"] < 1.01
        assert a["max_lift_transfer_bound_m3_s"] < 1e-7 and a["failed_triangles"] == 0


if __name__ == "__main__":
    check_hull()
    check_quadrature()
    check_reports()
    print("Verified polynomial coefficients, wet quadrature, transfer and archived decisions.")
