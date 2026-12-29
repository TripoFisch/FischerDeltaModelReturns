"""Darcy balance for the Newcastle model flumes, in SI units throughout."""

import numpy as np

from flume_measurements import G
from flume_newcastle import combine, parsed
from flume_physics import coupled
from flume_scores import errors, short
from flume_sources import read, save


def viscosity(t):
    # Cambridge University Press excerpt 9781107462779, equation 1.3.
    return 1.78e-6 / (1.0 + 0.0337 * t + 0.0002217 * t**2)


def materials(wet, slope, head, pointers, nu, diameter, wall):
    a = wet.area
    per = wet.perimeter + wet.interface[..., None] * wall
    r = a / np.maximum(per, 1.0e-20)
    drives = G * slope * a
    scale = np.sqrt(8.0 * G * slope * r)
    mode = np.asarray(pointers)
    smooth = mode < 3
    offset = np.where(mode == 1, 1.898, 1.567)
    ks = np.where(mode == 3, 0.01843, 0.01309)
    log_multiplier = np.where(smooth, 2.027, 0.0)
    inv = np.where(
        smooth,
        2.027 * np.log10(np.maximum(1.0e-25, diameter * r * scale / nu[:, None]))
        - offset,
        2.0 * np.log10(np.maximum(1.0e-25, 12.3 * r / ks)),
    )
    return r, drives, scale, inv, log_multiplier


def nonnegative_factor(force, inv, coef, drives):
    delta = np.stack([-force, force], axis=-1) / np.maximum(drives, 1.0e-25)
    ratio = np.maximum(0.0, 1.0 + delta)
    log = np.log10(np.maximum(1.0e-30, ratio)) * 0.5
    return ratio, np.maximum(0.0, inv + coef * log)


def drag(v, weight):
    x = v[..., 0] - v[..., 1]
    return weight * x * abs(x)


def solve_velocity(wet, slope, material, alpha, kind):
    _radius, drives, scale, inv, coeff = material
    valid = np.all(inv > 0, axis=1) & (wet.interface > 0)
    k = np.where(valid, alpha, 0.0)
    free = scale * inv.clip(min=0.0)
    if not np.any(k > 0):
        return free, 0.0, np.zeros(len(free)), 0.0
    weight = k * wet.interface
    if kind == "exact":
        # force is positive when the core transfers momentum to the bench.
        # Increasing force slows the core and accelerates the side water.
        lower = -drives[:, 1]
        upper = drives[:, 0]
        for _ in range(42):
            force = 0.5 * (upper + lower)
            ratio, factor = nonnegative_factor(force, inv, coeff, drives)
            v = scale * np.sqrt(ratio) * factor
            left = force - drag(v, weight)
            lower = np.where(left < 0, force, lower)
            upper = np.where(left < 0, upper, force)
        v = np.where(valid[:, None], v, free)
        residual = np.where(valid, left, 0.0)
        balance = np.max(abs(np.sum((1.0 - ratio) * drives, axis=1)))
    else:
        # Exact coupling for the free-flow friction coefficient. At a trial
        # depth below the roughness law's valid range do not couple a dry
        # or undefined surface. These cases are counted at the solutions.
        speeds = np.where(valid[:, None], free, np.ones_like(free))
        v = coupled(speeds, wet, k, slope)
        if kind == "corrected":
            force = drag(v, weight)
            _, factor = nonnegative_factor(force, inv, coeff, drives)
            speeds = np.where(valid[:, None], scale * factor, np.ones_like(free))
            v = coupled(speeds, wet, k, slope)
        v = np.where(valid[:, None], v, free)
        force = drag(v, weight)
        ratio, factor = nonnegative_factor(force, inv, coeff, drives)
        resistance = np.square(v / np.maximum(scale * factor, 1.0e-18))
        residual = np.where(
            valid, np.max(abs((resistance - ratio) * drives), axis=1), 0.0
        )
        balance = np.max(abs(np.sum((1.0 - ratio) * drives, axis=1)))
    assert np.all(np.isfinite(v)) and np.min(v) >= 0
    relative = np.abs(force) / np.maximum(np.sum(drives, axis=1), 1.0e-20)
    return v, balance, residual, np.where(valid, relative, 0.0)


def coefficient():
    return read("transfer")["fitted"]["exchange"]["drag"]


def control(c):
    if c == "viscosity":
        return lambda t: np.full_like(t, 1.0e-6)
    if c == "twenty":
        return lambda t: viscosity(np.full_like(t, 20.0))
    return viscosity


def hydraulics(rec, h, k, kind, diameter=4.0, wall=False, nu=None):
    sec = rec.sec
    wet = sec.wet(h)
    if nu is None:
        nu = viscosity(rec.data[:, 2])
    mat = materials(
        wet, sec.slope, rec.head, (rec.center, rec.bench), nu, diameter, wall
    )
    v, balance, residual, transfer = solve_velocity(wet, sec.slope, mat, k, kind)
    r, _drives, _scale, inv, _coeff = mat
    assert balance < 1.0e-12
    if kind == "exact":
        assert np.max(abs(residual)) < 1.0e-10
    status = {
        "force_residual": np.max(abs(residual)),
        "max_fraction_transferred": np.max(transfer),
        "invalid_wet_branches": int(((inv <= 0) & (wet.area > 0)).sum()),
        "dry_bench": int((wet.area[:, 1] <= 0).sum()),
    }
    re = 4.0 * r * v / nu[:, None]
    status["Re_min_wet"] = re[wet.area > 0].min()
    status["Re_below_3000_wet"] = int(((re < 3000.0) & (wet.area > 0)).sum())
    if rec.bench >= 3:
        d = 0.01843 if rec.bench == 3 else 0.01309
        status["below_ks"] = int((h - rec.head < d).sum())
    return (v * wet.area).sum(-1), status


def compare(rec, mode, drag):
    h, q, t = rec.data.T
    nu = control(mode)(t)
    D = 1.0 if mode == "radius" else 4.0
    k = 0.0 if mode in ("wall", "divided") else drag
    kind = mode if mode in ("exact", "corrected") else "frozen"

    def calculate(z):
        return hydraulics(rec, z, k, kind, D, mode == "wall", nu)

    predicted = rec.sec.invert(q, lambda z: calculate(z)[0])
    a, w = rec.sec.wet(predicted).totals()
    score = errors(rec.sec, rec.data, predicted, a, w)
    direct, forward = calculate(h)
    modeled, back = calculate(predicted)
    score["flow_pct"] = 100.0 * (direct / q - 1.0)
    score["flow_m3_s"] = direct - q
    score["inversion_m3_s"] = modeled - q
    check = {"at_measured_stage": forward, "at_inferred_stage": back}
    return score, check


def limits(cases):
    p = coefficient()
    out = {}
    for name, record in cases.items():
        h = record.data[:, 0]
        q, _diag = hydraulics(record, h, 0.0, "exact")
        q0, _ = hydraulics(record, h, 0.0, "frozen")
        np.testing.assert_array_equal(q, q0)
        wet = record.sec.wet(h)
        sec = record.sec
        mat = materials(
            wet,
            sec.slope,
            record.head,
            (record.center, record.bench),
            viscosity(record.data[:, 2]),
            4.0,
            False,
        )
        r, d, s, _inv, coef = mat
        v, _balance, _residual, transfer = solve_velocity(
            wet, sec.slope, (r, d, s, 1.0 / s, np.zeros_like(coef)), p, "exact"
        )
        assert np.max(abs(v - 1.0)) < 1.0e-9 and np.max(transfer) < 1.0e-9
        out[name] = {
            "max_equal_speed_error": np.max(abs(v - 1.0)),
            "max_equal_transfer": np.max(transfer),
        }
    return out


def main():
    cases = parsed()
    checks = limits(cases)
    panels = {}
    support = {}
    drag = coefficient()
    methods = (
        "divided",
        "wall",
        "frozen",
        "radius",
        "viscosity",
        "twenty",
        "corrected",
        "exact",
    )
    for key, rec in cases.items():
        results = {}
        diagnostics = {}
        for kind in methods:
            results[kind], diagnostics[kind] = compare(rec, kind, drag)
        panels[key] = results
        support[key] = diagnostics
    report = combine(panels, cases)
    print("all", short(report))
    save(
        "darcy", {"drag": drag, "limits": checks, "support": support, "scores": report}
    )


if __name__ == "__main__":
    main()
