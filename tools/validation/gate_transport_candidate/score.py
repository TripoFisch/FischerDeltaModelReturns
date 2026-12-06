"""Independent, read-only scoring of prescribed-carrier native transport controls.

NumPy and the standard library only. No producer or native-solver imports.
Continuum functions/checks retained from the frozen control scorer.
Donor-cell Fourier equality is a baseline-only gate; candidate difference is reported.
Original scorer SHA256: 6ac84dddcce664f6c20d7337a8e8a788e70142ebf28aab0f201869cf878d2a7c
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


ABS, REL = 1e-7, 1e-10
PROFILES = ("smooth", "hat")
CARRIERS = ("constant_same", "constant_opposed", "reversing_same", "reversing_opposed")
PLAN_SHA = "3b074e25b7e111ff907de10cdf25dce0ab5be590be6d20dd4e159e93854b6157"
COMPARISON_PLAN_SHA = "f5a2c803f931c25b2a82e182776e67fbaae7d5d046b3417702d754bc870b609c"
SCHEMES = ("DonorCell", "LimitedLinearMinmod")


class EvidenceError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise EvidenceError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def table(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(bool(rows), f"{Path(path).name}: empty table")
    return rows


def numbers(rows, key):
    value = np.array([float(row[key]) for row in rows])
    require(np.isfinite(value).all(), f"{key}: nonfinite value")
    return value


class Checks:
    def __init__(self):
        self.metrics, self.failures, self.count = {}, [], 0

    def close(self, name, actual, expected, atol=ABS, rtol=REL):
        actual, expected = np.broadcast_arrays(np.asarray(actual), np.asarray(expected))
        require(np.isfinite(actual).all() and np.isfinite(expected).all(), f"{name}: nonfinite arithmetic")
        delta = np.abs(actual - expected)
        bound = atol + rtol * np.maximum(np.abs(actual), np.abs(expected))
        self.count += delta.size
        self.metrics[name] = {"comparisons": int(delta.size), "max_abs_error": float(np.max(delta, initial=0)),
                              "max_excess": float(max(0., np.max(delta - bound, initial=0)))}
        if np.any(delta > bound):
            self.failures.append(name)


def displacement(time_s, carrier, u=.12, period=44712.):
    t = np.asarray(time_s, dtype=float)
    base = u * t if carrier.startswith("constant") else u * period / (2 * np.pi) * np.sin(2 * np.pi * t / period)
    return np.stack((base, -base if carrier.endswith("opposed") else base), axis=-1)


def step_mean_velocity(t0, dt, carrier, u=.12, period=44712.):
    t0, dt = np.asarray(t0), np.asarray(dt)
    base = np.full(t0.shape, u) if carrier.startswith("constant") else (
        u * np.cos(2 * np.pi * (t0 + dt / 2) / period) * np.sinc(dt / period))
    return np.column_stack((base, -base if carrier.endswith("opposed") else base))


def periodic_overlap(left, right, center, halfwidth, length):
    """Exact length in a periodic interval; independent of grid alignment."""
    center = center % length
    result = np.zeros_like(np.asarray(left, dtype=float))
    for image in (-1, 0, 1):
        lo, hi = center - halfwidth + image * length, center + halfwidth + image * length
        result += np.maximum(0., np.minimum(right, hi) - np.maximum(left, lo))
    return result


def exact_mass(left, right, profile, shift, length=4000., mass=50.):
    dx, center = right - left, (right + left) / 2
    if profile == "smooth":
        return mass * dx / length * (1 + .5 * np.sinc(dx / length)
                   * np.cos(2 * np.pi * (center - length / 2 - shift) / length))
    require(profile == "hat", "unknown profile")
    return mass / 1000. * periodic_overlap(left, right, length / 2 + shift, 500., length)


def slab_projection(x_edges, z_edges, mass=100., x_interval=(1500., 2500.), z_interval=(0., 10.)):
    """Conservative projection of the earlier physical release; z is depth."""
    x, z = np.asarray(x_edges), np.asarray(z_edges)
    require(np.all(np.diff(x) > 0) and np.all(np.diff(z) > 0), "projection edges must increase")
    ox = np.maximum(0., np.minimum(x[1:], x_interval[1]) - np.maximum(x[:-1], x_interval[0]))
    oz = np.maximum(0., np.minimum(z[1:], z_interval[1]) - np.maximum(z[:-1], z_interval[0]))
    return mass * ox[:, None] * oz[None, :] / ((x_interval[1] - x_interval[0]) * (z_interval[1] - z_interval[0]))


def chart_stats(mass, left, right, chart_center, length=4000.):
    """Moments of the piecewise-uniform field on an explicitly moving chart."""
    dx = right - left
    chart_center %= length
    first, second, seam = 0., 0., 0.
    for image in (-1, 0, 1):
        lo = np.maximum(left - chart_center + image * length, -length / 2)
        hi = np.minimum(right - chart_center + image * length, length / 2)
        valid = hi > lo
        a, b, density = lo[valid], hi[valid], mass[valid] / dx[valid]
        first += np.sum(density * (b * b - a * a) / 2)
        second += np.sum(density * (b ** 3 - a ** 3) / 3)
        interior = np.maximum(0., np.minimum(b, length / 2 - 500) - np.maximum(a, -length / 2 + 500))
        seam += np.sum(density * (b - a - interior))
    total = float(np.sum(mass))
    mean = float(first / total)
    z = np.sum(mass * np.sinc(dx / length) * np.exp(2j * np.pi * (left + right) / (2 * length))) / total
    amplitude = float(abs(z))
    return {"mass_kg": total, "chart_mean_offset_m": mean,
            "chart_variance_m2": float(second / total - mean * mean),
            "seam_band_mass_fraction": float(seam / total),
            "circular_centroid_m": float((np.angle(z) % (2 * np.pi)) * length / (2 * np.pi)) if amplitude > 1e-12 else None,
            "circular_variance": 1 - amplitude,
            "first_circular_moment": [float(z.real), float(z.imag)]}


def score_fields(actual, reference, discrete, left, right, shift, profile, volume):
    total = float(reference.sum())
    continuum = chart_stats(reference, left, right, 2000. + shift)
    observed = chart_stats(actual, left, right, 2000. + shift)
    donor = chart_stats(discrete, left, right, 2000. + shift)
    za = complex(*observed["first_circular_moment"])
    zr = complex(*continuum["first_circular_moment"])
    result = {"relative_l1_mass_error": float(np.sum(np.abs(actual - reference)) / total),
              "concentration_rmse_kgm3": float(np.sqrt(np.mean(((actual - reference) / volume) ** 2))),
              "max_concentration_error_kgm3": float(np.max(np.abs(actual - reference) / volume)),
              "max_discrete_mass_error_kg": float(np.max(np.abs(actual - discrete))),
              "circular_centroid_error_m": float(np.angle(za * zr.conjugate()) * 4000 / (2 * np.pi)) if abs(za) > 1e-12 and abs(zr) > 1e-12 else None,
              "observed": observed, "projected_continuum": continuum, "exact_discrete": donor}
    if profile == "hat":
        result["tails"] = {}
        for padding in (0., 250.):
            overlap = periodic_overlap(left, right, 2000. + shift, 500. + padding, 4000.) / (right - left)
            tail = float(np.sum(actual * (1 - overlap)) / total)
            floor = float(np.sum(reference * (1 - overlap)) / total)
            result["tails"][str(int(padding))] = {"outside_support_mass_fraction": tail,
                "projection_only_mass_fraction": floor, "excess_over_projection": tail - floor}
    return result


def score_case(directory):
    directory = Path(directory)
    meta = read_json(directory / "metadata.json")
    require(meta["schema"] == 1, "unsupported schema")
    scheme = meta.get("scheme")
    require(scheme in SCHEMES, "explicit supported scheme required")
    require(meta.get("comparison_plan_sha256") == COMPARISON_PLAN_SHA, "comparison plan hash differs")
    carrier, dx, courant = meta["carrier"], float(meta["dx_m"]), float(meta["target_advection_courant"])
    require(carrier in CARRIERS and dx in (500., 250., 125.) and courant in (.002, .2), "case outside frozen matrix")
    for key, value in {"length_m": 4000., "width_m": 500., "layer_depth_m": 20., "layers": 2,
                       "salinity_psu": 30., "u_max_ms": .12, "period_s": 44712., "duration_s": 44712.}.items():
        require(meta[key] == value, f"{key}: differs from frozen protocol")
    require(meta.get("plan_sha256") == PLAN_SHA, "missing or differing frozen plan hash")
    for key in ("dispersion_m", "exchange_ms", "entrainment", "instability_exchange_ms"):
        require(meta["closures"][key] == 0., f"active closure {key}")
    steps = table(directory / "steps.csv")
    t0, dt = numbers(steps, "t0_s"), numbers(steps, "dt_s")
    require(np.all(dt > 0), "positive step durations required")
    require(np.all(np.diff(t0) > 0), "actual step start clocks must be unique and increasing")
    check = Checks()
    clock_tol = 1e-7 + 1e-12 * 44712.
    require(np.all(dt <= courant * dx / .12 + clock_tol), "step exceeds declared maximum carrier timestep")
    if "steps" in meta:
        require(meta["steps"] == len(steps), "metadata step count differs")
    check.close("step_index", numbers(steps, "step"), np.arange(len(steps)), 0., 0.)
    check.close("step_clock", np.r_[t0[0], t0[1:] - (t0 + dt)[:-1], (t0 + dt)[-1]], np.r_[0., np.zeros(len(steps) - 1), 44712.], clock_tol, 0.)
    sample_times = np.arange(9) * 5589.
    if "snapshot_times_s" in meta:
        require(np.array_equal(meta["snapshot_times_s"], sample_times), "metadata snapshot support differs")
    ends = t0 + dt
    ends_at = [0]
    for time in sample_times[1:]:
        matches = np.flatnonzero(np.abs(ends - time) <= clock_tol)
        require(len(matches) == 1, "missing or duplicate exact common snapshot endpoint")
        ends_at.append(int(matches[0]) + 1)
    require(np.all(np.diff(ends_at) > 0) and ends_at[-1] == len(steps), "invalid snapshot clock")
    requested = np.column_stack([numbers(steps, f"requested_q{k}_m3s") for k in range(2)])
    accepted = np.column_stack([numbers(steps, f"accepted_q{k}_m3s") for k in range(2)])
    expected_velocity = step_mean_velocity(t0, dt, carrier)
    check.close("analytic_requested_q", requested, 10000. * expected_velocity, 1e-7, 1e-12)
    check.close("accepted_requested_q", accepted, requested, 1e-7, 1e-12)
    check.close("spatial_q_deviation", numbers(steps, "max_q_spatial_deviation_m3s"), 0., 1e-7, 0.)
    check.close("water_cap_count", numbers(steps, "water_cap_count"), 0., 0., 0.)
    check.close("min_q_ratio", numbers(steps, "min_q_ratio"), 1., 1e-12, 0.)
    check.close("dispersion_exchange", numbers(steps, "dispersion_exchange_m3"), 0., 0., 0.)
    volume = 10000. * dx
    nu = np.abs(accepted) * dt[:, None] / volume
    require(np.all(nu <= courant + 1e-12), "advective Courant exceeds declaration")
    check.close("donor_fraction", numbers(steps, "max_donor_fraction"), np.max(nu, axis=1), 1e-12, 1e-12)
    check.close("minimum_volume", numbers(steps, "min_volume_m3"), volume)
    check.close("volume_deviation", numbers(steps, "max_volume_deviation_m3"), 0.)
    if carrier.startswith("reversing"):
        for change in (44712. / 4, 3 * 44712. / 4):
            require(not np.any((t0 < change - clock_tol) & (ends > change + clock_tol)), "step crosses carrier sign reversal")
    n = int(4000 / dx)
    left, right = np.arange(n) * dx, (np.arange(n) + 1) * dx
    snapshots = table(directory / "snapshots.csv")
    require(len(snapshots) == 9 * 2 * n * 2, "incomplete or extra snapshot rows")
    raw = np.full((9, 2, n, 2, 3), np.nan)
    for row in snapshots:
        require(row["profile"] in PROFILES, "unknown snapshot profile")
        p = PROFILES.index(row["profile"])
        t, c, layer = float(row["time_s"]), float(row["cell"]), float(row["layer"])
        require(c == int(c) and 0 <= c < n and layer in (0., 1.), "invalid cell/layer identity")
        times = np.flatnonzero(np.abs(sample_times - t) <= clock_tol)
        require(len(times) == 1, "snapshot time outside exact common support")
        j, c, layer = int(times[0]), int(c), int(layer)
        require(np.isnan(raw[j, p, c, layer]).all(), "duplicate snapshot row")
        require(float(row["x_left_m"]) == left[c] and float(row["x_right_m"]) == right[c], "cell edge mapping differs")
        raw[j, p, c, layer] = [float(row[key]) for key in ("volume_m3", "salt_psu_m3", "dye_kg")]
    require(np.isfinite(raw).all() and np.all(raw >= 0), "nonfinite or negative raw inventory")
    check.close("cell_water", raw[..., 0], volume)
    check.close("cell_salt", raw[..., 1], 30. * volume)
    check.close("layer_dye_mass", raw[..., 2].sum(axis=2), 50.)
    initial = np.column_stack([exact_mass(left, right, profile, 0.) for profile in PROFILES])
    check.close("initial_dye", raw[0, ..., 2], np.transpose(np.repeat(initial[:, :, None], 2, axis=2), (1, 0, 2)))
    theta = 2 * np.pi * np.arange(n) / n
    spectrum = np.repeat(np.fft.fft(initial, axis=0)[:, :, None], 2, axis=2)
    discrete = np.empty((9, 2, n, 2))
    discrete[0] = np.transpose(np.repeat(initial[:, :, None], 2, axis=2), (1, 0, 2))
    for j in range(1, 9):
        sl = slice(ends_at[j - 1], ends_at[j])
        for layer in range(2):
            sign = np.sign(accepted[sl, layer])
            multiplier = (1 - nu[sl, layer, None]) + nu[sl, layer, None] * np.exp(-1j * sign[:, None] * theta[None, :])
            spectrum[:, :, layer] *= np.prod(multiplier, axis=0)[:, None]
        inverse = np.fft.ifft(spectrum, axis=0)
        check.close(f"discrete_imaginary_{j}", inverse.imag, 0.)
        discrete[j] = np.transpose(inverse.real, (1, 0, 2))
    if scheme == "DonorCell":
        check.close("exact_discrete_dye", raw[..., 2], discrete)
    else:
        check.metrics["different_method_donor_reference"] = {
            "hard_gate": False, "comparisons": int(discrete.size),
            "max_abs_difference_kg": float(np.max(np.abs(raw[..., 2] - discrete)))}
    lower = np.min(raw[0, ..., 2], axis=1)[None, :, None, :]
    upper = np.max(raw[0, ..., 2], axis=1)[None, :, None, :]
    check.close("discrete_initial_lower_bound_violation", np.maximum(lower - raw[..., 2], 0.), 0.)
    check.close("discrete_initial_upper_bound_violation", np.maximum(raw[..., 2] - upper, 0.), 0.)
    shifts = displacement(sample_times, carrier)
    rows = []
    for j, time in enumerate(sample_times):
        for p, profile in enumerate(PROFILES):
            for layer in range(2):
                reference = exact_mass(left, right, profile, shifts[j, layer])
                row = {"time_s": float(time), "profile": profile, "layer": layer,
                       **score_fields(raw[j, p, :, layer, 2], reference, discrete[j, p, :, layer], left, right, shifts[j, layer], profile, volume)}
                row["unbounded_donor_reference_variance_increment_m2"] = float(np.sum(nu[:ends_at[j], layer] * (1 - nu[:ends_at[j], layer])) * dx ** 2)
                rows.append(row)
    summary = {}
    for profile in PROFILES:
        for layer in range(2):
            values = [row["relative_l1_mass_error"] for row in rows if row["profile"] == profile and row["layer"] == layer and row["time_s"] > 0]
            summary[f"{profile}_layer{layer}"] = {"rms_over_eight_noninitial_common_times": float(np.sqrt(np.mean(np.square(values)))),
                "maximum": max(values), "final": values[-1],
                "rms_concentration_error_over_eight_noninitial_times": float(np.sqrt(np.mean(np.square([
                    row["concentration_rmse_kgm3"] for row in rows
                    if row["profile"] == profile and row["layer"] == layer and row["time_s"] > 0]))))}
    return {"status": "pass" if not check.failures else "fail", "case": directory.name,
            "carrier": carrier, "dx_m": dx, "target_advection_courant": courant, "scheme": scheme,
            "checks": check.metrics, "failed_checks": check.failures, "scalar_checks": check.count,
            "step_count": len(steps), "common_times_s": sample_times.tolist(),
            "velocity_rmse_ms": float(np.sqrt(np.mean((accepted / 10000. - expected_velocity) ** 2))),
            "max_integrated_displacement_error_m": float(np.max(np.abs(np.cumsum(accepted * dt[:, None] / 10000., axis=0) - displacement(ends, carrier)))),
            "continuum_l1_summary": summary, "scores": rows,
            "limitations": ["Step uniformity/cap diagnostics are producer-reported; complete face arrays are not reconstructed.",
                "Linear moments are moving periodic-chart moments, not unwrapped moments. The unbounded variance formula is diagnostic only.",
                "Physical mixing is zero. Prescribed-carrier results do not validate or repair coupled hydraulics."],
            "input_sha256": {name: sha(directory / name) for name in ("metadata.json", "steps.csv", "snapshots.csv")}}


def score_package(directory):
    directory = Path(directory)
    found = sorted(directory.rglob("metadata.json"))
    expected = {(carrier, dx, courant) for carrier in CARRIERS for dx in (500., 250., 125.) for courant in (.002, .2)}
    seen, cases, errors = set(), [], []
    for path in found:
        try:
            meta = read_json(path)
            identity = (meta["carrier"], float(meta["dx_m"]), float(meta["target_advection_courant"]))
            require(identity not in seen, "duplicate case identity")
            seen.add(identity)
            cases.append(score_case(path.parent))
        except (EvidenceError, ValueError, KeyError, OSError) as error:
            errors.append({"case": path.parent.name, "error": str(error)})
    if len({case["scheme"] for case in cases}) != 1:
        errors.append({"case": "scheme", "error": "mixed or empty scheme package"})
    if seen != expected:
        errors.append({"case": "matrix", "missing": sorted(expected - seen), "unexpected": sorted(seen - expected)})
    spatial = []
    lookup = {(case["carrier"], case["dx_m"], case["target_advection_courant"]): case for case in cases}
    for carrier in CARRIERS:
        for courant in (.002, .2):
            group = [lookup.get((carrier, dx, courant)) for dx in (500., 250., 125.)]
            if any(case is None for case in group):
                continue
            for profile in PROFILES:
                for layer in range(2):
                    key = f"{profile}_layer{layer}"
                    values = [case["continuum_l1_summary"][key]["rms_over_eight_noninitial_common_times"] for case in group]
                    spatial.append({"carrier": carrier, "courant": courant, "profile": profile, "layer": layer,
                        "dx_m": [500., 250., 125.], "common_time_rms_l1_errors": values,
                        "successive_log2_error_ratios": [float(np.log2(a / b)) if min(a, b) > 1e-12 else None for a, b in zip(values, values[1:])],
                        "monotone_decrease": all(a > b for a, b in zip(values, values[1:]))})
    temporal = []
    for carrier in CARRIERS:
        for dx in (500., 250., 125.):
            group = [lookup.get((carrier, dx, courant)) for courant in (.002, .2)]
            if any(case is None for case in group):
                continue
            for profile in PROFILES:
                for layer in range(2):
                    key = f"{profile}_layer{layer}"
                    values = [case["continuum_l1_summary"][key]["rms_over_eight_noninitial_common_times"] for case in group]
                    temporal.append({"carrier": carrier, "dx_m": dx, "profile": profile, "layer": layer,
                        "courant": [.002, .2], "common_time_rms_l1_errors": values,
                        "error_at_small_minus_large_timestep": values[0] - values[1]})
    return {"status": "pass" if not errors and len(cases) == 24 and all(c["status"] == "pass" for c in cases) else "fail",
            "classification": "synthetic known-answer scalar transport; no field skill", "plan_sha256": PLAN_SHA,
            "score_sha256": sha(__file__), "comparison_plan_sha256": COMPARISON_PLAN_SHA, "scalar_checks": sum(c["scalar_checks"] for c in cases),
            "declared_cases": 24, "scored_cases": len(cases), "errors": errors, "cases": cases,
            "spatial_comparisons": spatial, "courant_comparisons": temporal,
            "temporal_scope": "Both Courant variants retained; two levels establish sensitivity, not temporal order."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = score_case(args.directory) if (args.directory / "metadata.json").is_file() else score_package(args.directory)
    except (EvidenceError, KeyError, OSError, ValueError) as error:
        result = {"status": "fail", "error": str(error), "score_sha256": sha(__file__)}
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
