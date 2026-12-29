"""Equate the power of rectangular and rotating tides to work in each wet prism."""

from time import monotonic

import numpy as np
import shoal_stress as prior

from history import WORK, digest, modes, pressure, tests


def equivalent(velocity, terms, block=128):
    """Apply one scalar drag to both components, integrated over all phases."""
    n, c, d = velocity.shape
    assert d == 2 and terms.shape[1] == c
    scale = np.empty(n)
    energy = np.empty(n)
    basis = np.r_[terms.real.T, -terms.imag.T]
    for start in range(0, n, block):
        sl = slice(start, start + block)
        q = velocity[sl]
        u = np.c_[q[:, :, 0].real, q[:, :, 0].imag] @ basis
        v = np.c_[q[:, :, 1].real, q[:, :, 1].imag] @ basis
        w = u * u + v * v
        speed = np.sqrt(w)
        a = w.sum(1)
        energy[sl] = a / len(terms)
        scale[sl] = np.divide(
            (speed * w).sum(1), a, out=np.zeros_like(a), where=a > 0.0
        )
    assert np.isfinite(scale).all() and np.min(scale) >= 0.0
    return scale, energy


def analytic():
    z = np.exp(2j * np.pi * np.arange(16384) / 16384)[:, None]
    uv = np.array([[1, 0], [0, 1], [1, 1j], [1, 1], [0, 0], [1, 1.5j]], dtype=complex)
    a, b = equivalent(uv[:, None, :], z, 3)
    h = 8.0 / (3.0 * np.pi)
    np.testing.assert_allclose(
        a[:5], [h, h, 1.0, h * np.sqrt(2), 0.0], rtol=1.0e-11, atol=1.0e-13
    )
    np.testing.assert_allclose(
        b, 0.5 * np.sum(abs(uv) ** 2, axis=1), rtol=1.0e-11, atol=1.0e-12
    )
    assert abs(a[2] - 1.0) < 1.0e-12
    spin = np.stack([uv, 0.3j * np.roll(uv, 1, axis=1)], axis=1)
    y = np.c_[z, z**5]
    ref, energy = equivalent(spin, y, 2)
    m = np.linalg.norm(np.einsum("akd,tk->atd", spin, y).real, axis=2)
    power = np.mean(m**3, axis=1)
    err = max(abs(ref * energy - power))
    assert err < 1.0e-12
    rotated = spin @ np.array([[0.8, 0.6], [-0.6, 0.8]])
    aa, bb = equivalent(rotated, y)
    same = max(max(abs(ref - aa)), max(abs(energy - bb)))
    assert same < 1.0e-12
    return {
        "rectilinear": h,
        "speed_ms": a.tolist(),
        "energy": b.tolist(),
        "combined_power_mismatch": err,
        "rotation_mismatch": same,
    }


def fields(model, forcing, reference):
    terms = []
    worst = 0.0
    for w, coef in zip(forcing.freq, forcing.coefficients, strict=True):
        wave = model.solve(w)
        sf = tests.probe(wave, reference)[0]
        assert abs(sf) > 1.0e-5
        terms.append(wave.velocity * (coef / sf))
        worst = max(worst, max(wave.budget["errors"].values()))
        assert worst < 1.0e-7
    return np.stack(terms, axis=1), worst


def close(model, sites, year, name, method):
    _, law, coef, design = modes.shoal_modes.fit(year)
    forcing = prior.modes(law, coef, design, 0, method)
    speed = np.full(len(model.tri), 0.5)
    unit = pressure.G * prior.MANNING**2 * model.depth ** (-4.0 / 3.0)
    np.testing.assert_allclose(model.rate, speed * unit, rtol=1.0e-12)
    log = []
    start = monotonic()
    for k in range(prior.MAX_STEPS):
        model.rate = unit * speed
        velocity, residual = fields(model, forcing, sites["9414290"])
        target, energy = equivalent(velocity, forcing.terms)
        weight = energy * model.volume * unit
        error = prior.comparison(weight, speed, target)
        log.append(
            {
                "pass": k + 1,
                "seconds": monotonic() - start,
                "residual": residual,
                "old_max": speed.max(),
                "target_max": max(target),
                "power_over_density": weight @ target,
                **error,
            }
        )
        print(
            year,
            name,
            k + 1,
            round(error["rate_mismatch"], 6),
            round(log[-1]["seconds"], 2),
            flush=True,
        )
        if (
            error["rate_mismatch"] < 0.001
            and error["relative_dissipation_mismatch"] < 0.005
        ):
            break
        speed = (1.0 - prior.RELAX) * speed + prior.RELAX * target
    else:
        return {"passing": False, "reason": "iteration limit", "iterations": log}, None
    separate, weight = equivalent(velocity, forcing.shifted)
    shifted = prior.comparison(weight * model.volume * unit, speed, separate)
    good = shifted["relative_dissipation_mismatch"] < 0.005
    bands = np.digitize(model.depth, [2.0, 6.0, 12.0])
    report = {
        "passing": bool(good),
        "shifted": shifted,
        "iterations": log,
        "labels": forcing.names,
        "count": len(forcing.terms),
        "quantiles": [0, 0.1, 0.5, 0.9, 0.99, 1],
        "effective_ms": {
            label: prior.describe(speed, bands == k)
            for k, label in enumerate(("0_to_2m", "2_to_6m", "6_to_12m", "12m_plus"))
        },
        "total": prior.describe(speed, model.depth > 0.0),
    }
    if good:
        path = WORK / ("scale-" + year + "-" + name + ".npy")
        assert not path.exists()
        np.save(path, speed, allow_pickle=False)
        report.update(file=path.name, sha256=digest(path))
        return report, speed
    return report, None
