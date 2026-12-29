"""Temporal energy-equivalent Manning drag. Keep one flux per shared face."""

from dataclasses import dataclass

import numpy as np
from prism_balance import G

EIGHT = ("M2", "N2", "S2", "K2", "K1", "O1", "P1", "Q1")
CASES = ("normal", "amplitude", "ellipse", "compound")
RELAX = 0.5
MAX_STEPS = 30
MANNING = 0.020


def mean_tangent(model, flow):
    # A transport-weighted normal means width is insufficient. Each signed
    # orthogonal volume flux contributes in proportion to its full area.
    signs = abs(model.B)
    count = np.asarray(signs.sum(axis=0)).ravel()
    assert ((count == 1) | (count == 2)).all()
    whole = np.zeros(len(flow), dtype=complex)
    for axis, op in enumerate(model.estimate):
        cells = op @ flow
        average = (signs.T @ cells) / count
        select = model.axis != axis
        whole[select] = average[select]
    return whole


def effective(normal, tangent, terms, method, block=128):
    assert normal.shape == tangent.shape and normal.ndim == 2
    nf, nterms = normal.shape
    assert terms.shape[1] == nterms
    if method in ("normal", "amplitude"):
        assert nterms == 1
        a = abs(normal[:, 0])
        if method == "amplitude":
            a = np.hypot(a, abs(tangent[:, 0]))
        return 8.0 * a / (3.0 * np.pi), 0.5 * abs(normal[:, 0]) ** 2
    # The mean normal kinetic weight conserves combined drag power when
    # multiplying an entire family of independent forcing amplitudes.
    scale = np.zeros(nf)
    energy = np.zeros(nf)
    # Real-valued products with conjugation already accounted for in the
    # coefficient convention. Avoid materializing all 8,688 hourly fields.
    t = np.r_[terms.real.T, -terms.imag.T]
    for k in range(0, nf, block):
        idx = slice(k, k + block)
        u = np.c_[normal[idx].real, normal[idx].imag] @ t
        v = np.c_[tangent[idx].real, tangent[idx].imag] @ t
        uu = u * u
        power = np.sum(uu * np.sqrt(uu + v * v), axis=1)
        weight = uu.sum(axis=1)
        energy[idx] = weight / len(terms)
        scale[idx] = np.divide(
            power, weight, out=np.zeros_like(power), where=weight > 0.0
        )
    assert np.isfinite(scale).all() and scale.min() >= 0
    return scale, energy


def analytic_checks():
    # A sine along the section normal, a circle, proportional motion and
    # a physically closed face. Independent of the Bay fit.
    phases = np.exp(2j * np.pi * np.arange(16384) / 16384)[:, None]
    normal = np.array([1, 1, 1, 0], dtype=complex)[:, None]
    tangent = np.array([0, 1j, 1, 1], dtype=complex)[:, None]
    alpha = 8.0 / (3.0 * np.pi)
    target = np.array([alpha, 1.0, alpha * np.sqrt(2.0), 0.0])
    ratio, weights = effective(normal, tangent, phases, "ellipse")
    assert np.allclose(ratio, target, atol=1.0e-12, rtol=1.0e-12)
    assert np.allclose(weights, [0.5, 0.5, 0.5, 0], atol=1.0e-12, rtol=1.0e-12)
    amp, _ = effective(normal, tangent, phases, "amplitude")
    ortho, _rho = effective(normal, np.zeros_like(tangent), phases, "normal")
    assert abs(ortho[0] - alpha) < 1.0e-12
    pair = np.c_[normal, 0.2j * normal]
    side = np.c_[tangent, -0.3 * tangent]
    terms = np.c_[phases, phases**3]
    combined, energy = effective(pair, side, terms, "compound", 2)
    u = (pair @ terms.T).real
    v = (side @ terms.T).real
    direct = np.mean(u * u * np.hypot(u, v), axis=1)
    assert np.allclose(energy * combined, direct, atol=2.0e-12, rtol=0)
    return {
        "cases": ["normal", "circular", "aligned", "closed"],
        "expected": target.tolist(),
        "computed": ratio.tolist(),
        "amplitude_approximation": amp.tolist(),
        "max_power_error": max(abs(energy * combined - direct)),
    }


@dataclass
class Forcing:
    patch: int
    names: tuple
    freq: np.ndarray
    coefficients: np.ndarray
    terms: np.ndarray
    shifted: np.ndarray


def modes(law, coef, history, ref, method):
    assert method in CASES
    names = EIGHT if method == "compound" else ("M2",)
    indices = [law["names"].tolist().index(term) for term in names]
    frequencies = 2 * np.pi * law["frq"][indices] / 3600.0
    if method == "compound":
        assert len(history) == 362 * 24
        terms = history[::2, indices]
        shifted = history[1::2, indices]
    else:
        terms = np.exp(2j * np.pi * np.arange(512) / 512)[:, None]
        shifted = terms * np.exp(1j * np.pi / 512)
    return Forcing(ref, names, frequencies, coef[indices], terms, shifted)


def velocity(model, forcing):
    normal = []
    transverse = []
    worst = 0.0
    for w, c in zip(forcing.freq, forcing.coefficients, strict=True):
        x = model.solve(w)
        worst = max(worst, max(x.budget["errors"].values()))
        ref = x.level[forcing.patch]
        assert abs(ref) > 1.0e-5
        q = x.flow * c / ref
        normal.append(q / model.area)
        transverse.append(mean_tangent(model, q))
    return np.stack(normal, axis=1), np.stack(transverse, axis=1), worst


def describe(values, mask):
    if not mask.any():
        return {"n": 0}
    return {
        "n": int(mask.sum()),
        "quantiles": np.quantile(values[mask], [0, 0.1, 0.5, 0.9, 0.99, 1]).tolist(),
    }


def comparison(weight, applied, expected):
    power = weight @ expected
    assert power > 0.0
    miss = np.sqrt((weight @ (expected - applied) ** 2) / (weight @ expected**2))
    fraction = abs(weight @ (applied - expected)) / power
    return {
        "rate_mismatch": float(miss),
        "relative_dissipation_mismatch": float(fraction),
    }


def closure(model, forcing, method):
    unit = G * MANNING**2 * model.depth ** (-4.0 / 3.0)
    initial = model.rate.copy()
    scale = np.full(len(unit), 0.5)
    assert np.allclose(initial, scale * unit, rtol=1.0e-12, atol=1.0e-15)
    log = []
    for k in range(MAX_STEPS):
        model.rate = unit * scale
        u, v, err = velocity(model, forcing)
        target, energy = effective(u, v, forcing.terms, method)
        mass = model.mass * model.area**2
        weight = energy * mass * unit
        check = comparison(weight, scale, target)
        diagnostic = {
            "step": k + 1,
            **check,
            "worst_linear_residual": err,
            "max_component_velocity_ms": float(np.max(abs(u))),
            "min_speed_ms": float(min(target)),
            "max_speed_ms": float(max(target)),
        }
        log.append(diagnostic)
        if (
            check["rate_mismatch"] < 0.001
            and check["relative_dissipation_mismatch"] < 0.005
        ):
            break
        scale = (1 - RELAX) * scale + RELAX * target
    else:
        return {"admissible": False, "iterations": log, "reason": "not converged"}, None
    alternate, shift_energy = effective(u, v, forcing.shifted, method)
    sensitivity = comparison(shift_energy * mass * unit, scale, alternate)
    shifted_ok = sensitivity["relative_dissipation_mismatch"] < 0.005
    d = model.depth
    labels = ("below_2m", "2_to_6m", "6_to_12m", "above_12m")
    band = np.digitize(d, [2.0, 6.0, 12.0])
    stats = {name: describe(scale, band == i) for i, name in enumerate(labels)}
    summary = {
        "admissible": bool(shifted_ok),
        "iterations": log,
        "analysis_terms": forcing.names,
        "phase_samples": len(forcing.terms),
        "shifted": sensitivity,
        "speed_ms_by_depth": stats,
        "speed_ms_total": describe(scale, d > 0),
        "quantiles": [0, 0.1, 0.5, 0.9, 0.99, 1],
        "max_rate_s_inverse": float(np.max(model.rate)),
    }
    if method in ("normal", "amplitude"):
        physical, _ = effective(u, v, forcing.terms, "ellipse")
        summary["difference_to_resolved_cycle"] = comparison(weight, scale, physical)
    return summary, scale.copy()
