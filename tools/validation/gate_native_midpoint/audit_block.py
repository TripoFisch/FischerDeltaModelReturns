"""Independent, read-only native midpoint block audit; no producer imports."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np

QUANTITIES = ("water_m3", "salt_psum3", "dye_kg")
STATE_KEYS = ("volume_m3", "salt_psum3", "dye_kg")
OWNERS = ("bay", "coast", "channel")
PRIMARY = ((500, 120), (500, 60), (500, 30), (250, 60), (125, 60))
MODE_IDS = tuple(f"mode-dx{x}-dt{t}" for x in (500, 250, 125) for t in (30, 60))
DYE_IDS = tuple(f"tide-dx{x}-dt{t}" for x, t in PRIMARY) + ("still", "zero", "constant")
LAWS = dict.fromkeys(("manning", "interfacial", "entrainment", "exchange", "instability_exchange", "dispersion"), 0.0)
LAWS["courant"] = 0.7
LIMITS = {"level_m": 1e-8, "interface_m": 1e-8, "salinity_psu": 1e-8, "dye_kgm3": 1e-13}


def require(condition, message):
    if not bool(condition):
        raise ValueError(message)


def finite(value, name):
    a = np.asarray(value, dtype=float)
    require(np.isfinite(a).all(), f"{name}: nonfinite values")
    return a


def close(actual, expected, name, *, atol=1e-10, rtol=1e-9):
    a, b = finite(actual, name), finite(expected, name)
    require(a.shape == b.shape, f"{name}: shape {a.shape} != {b.shape}")
    delta = np.abs(a - b)
    require(np.all(delta <= atol + rtol * np.abs(b)), f"{name}: mismatch, max {float(delta.max(initial=0))}")
    return float(delta.max(initial=0))


def shaped(arrays, key, shape):
    a = finite(arrays[key], key)
    require(a.shape == shape, f"{key}: shape {a.shape} != {shape}")
    return a


def json_finite(value):
    if isinstance(value, dict):
        return all(json_finite(v) for v in value.values())
    if isinstance(value, list):
        return all(json_finite(v) for v in value)
    return not isinstance(value, float) or math.isfinite(value)


def read_json(path):
    value = json.loads(path.read_text(encoding="utf-8"))
    require(json_finite(value), f"{path.name}: nonfinite JSON")
    return value


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clock(times, duration, interval, result):
    t = finite(times, "time_s")
    require(t.ndim == 1 and len(t) > 0 and t[0] == 0, "clock must start at zero")
    expected = np.minimum(np.arange(len(t), dtype=float) * interval, duration)
    require(np.array_equal(t, expected) and np.all(np.diff(t) > 0), "clock has omitted/duplicate/off-grid states")
    require(result["accepted_until_s"] == t[-1], "accepted time differs from raw clock")
    failures = result["failures"]
    if result["status"] == "complete":
        require(t[-1] == duration and not failures, "false completion claim")
    else:
        require(result["status"] == "refused" and failures and t[-1] < duration, "invalid refusal record")
        for row in failures:
            require(row["time_s"] == t[-1], "refusal time differs from accepted prefix")
            require(all(row.get(k) is True for k in ("state_unchanged", "config_unchanged", "audit_unchanged")), "refusal did not restore all state")
    return t


def chain_reference(initial, times, dx, *, gravity=9.81, depth=40.0):
    """Analytic closed-chain eigenbasis, independent of the producer's expm."""
    initial, times = finite(initial, "initial"), finite(times, "reference times")
    n = len(initial)
    i, k = np.arange(n), np.arange(n)
    basis = np.sqrt(2 / n) * np.cos(np.pi * (i[:, None] + .5) * k / n)
    basis[:, 0] /= math.sqrt(2)
    coefficient = basis.T @ initial
    omega = 2 * math.sqrt(gravity * depth) / dx * np.sin(np.pi * k / (2 * n))
    phase = times[:, None] * omega
    level = (np.cos(phase) * coefficient) @ basis.T
    integrated = (times[:, None] * np.sinc(phase / np.pi) * coefficient) @ basis.T
    velocity = -gravity / dx * np.diff(integrated, axis=1)
    return level, velocity


def audit_mode(declaration, a, result, identity, method):
    _, sx, st = identity.split("-")
    dx, interval = int(sx[2:]), int(st[2:])
    n = 4000 // dx
    require(declaration["method"] == method and result["method"] == method, "mode method mismatch")
    require(declaration["duration_s"] == 600 and declaration["exchange_s"] == interval, "mode duration/interval changed")
    require(result["dx_m"] == dx and result["exchange_s"] == interval, "mode result identity changed")
    graph = declaration["graph"]
    expected_graph = {"storage_m2": [500 * dx] * n, "area_m2": [20000] * (n - 1),
                      "distance_m": [dx] * (n - 1), "depth_m": [40] * n,
                      "edges": [[i, i + 1] for i in range(n - 1)], "external_nodes": 0,
                      "gravity": 9.81, "forcing": "zero"}
    require(graph == expected_graph, "mode fixed graph changed")
    t = clock(a["time_s"], 600, interval, result)
    eta = shaped(a, "eta_m", (len(t), n))
    velocity = shaped(a, "velocity_ms", (len(t), n + 1))
    require(np.all(eta + 40 > .01), "nonwet mode state")
    require(np.all(velocity[:, (0, -1)] == 0) and np.all(velocity[0] == 0), "closed/initial velocity is nonzero")
    nominal = 1e-4 * np.cos(np.pi * (n - 1) * (np.arange(n) + .5) / n)
    close(eta[0], nominal, "mode initial condition", atol=2e-13, rtol=0)
    re, ru = chain_reference(eta[0], t, dx)
    close(shaped(a, "reference_eta_m", re.shape), re, "independent mode reference eta")
    close(shaped(a, "reference_velocity_ms", ru.shape), ru, "independent mode reference velocity")
    norm2 = 9.81 * 500 * dx * np.sum(eta[0] ** 2)
    error = np.sqrt((9.81 * 500 * dx * np.sum((eta - re) ** 2, axis=1)
                     + 20000 * dx * np.sum((velocity[:, 1:-1] - ru) ** 2, axis=1)) / norm2)
    energy = .5 * (9.81 * 500 * dx * np.sum(eta ** 2, axis=1)
                   + 20000 * dx * np.sum(velocity[:, 1:-1] ** 2, axis=1))
    close(shaped(a, "relative_error", t.shape), error, "mode error reconstruction")
    close(shaped(a, "energy", t.shape), energy, "mode energy reconstruction")
    drift = np.max(np.abs(energy / energy[0] - 1))
    close(result["maximum_relative_error"], error.max(), "mode maximum error")
    close(result["maximum_relative_energy_drift"], drift, "mode maximum energy drift")
    return {"maximum_relative_error": float(error.max()), "maximum_relative_energy_drift": float(drift),
            "time_s": t.tolist(), "relative_error": error.tolist(), "relative_energy_change": (energy / energy[0] - 1).tolist()}


def expected_dye(identity):
    if identity.startswith("tide-"):
        _, x, t = identity.split("-")
        dx, interval = int(x[2:]), int(t[2:])
    else:
        dx, interval = 500, 60
    return {"dx": dx, "interval": interval, "duration": 3600 if identity == "still" else 89424,
            "constant": 2e-6 if identity in ("still", "constant") else 0.,
            "release": 100 if identity.startswith("tide-") else 0.}


def dye_recipe(case, identity):
    e = expected_dye(identity)
    require(case["id"] == identity and case["layers"] == 1, "dye identity/layers changed")
    require(case["dt_s"] == e["interval"] and case["duration_s"] == e["duration"], "dye clock recipe changed")
    require(case["laws"] == LAWS and case["tol"] == LIMITS, "dye physics/tolerances changed")
    require(case["iteration"] == {"max_iter": 40, "relax": .7, "carry": 0,
                                  "failure": "restore all owners; retain failed case; no hidden retry"}, "owner iteration changed")
    require(case["cell_lengths_m"] == [e["dx"]] * (4000 // e["dx"]), "cell layout changed")
    require(case["basin_area_m2"] == [20000000, 80000000] and case["basin_bed_m"] == [-40, -40], "owner geometry changed")
    require(all(case["geometry"][k] == v for k, v in (("length_m", 4000), ("width_m", 500), ("depth_m", 40))), "channel geometry changed")
    require(case["family"] == ("still_homogeneous" if identity == "still" else "tide_top"), "forcing family changed")
    require(case.get("release_kg", 0) == e["release"] and case.get("constant_tracer_kgm3", 0) == e["constant"], "dye initialization recipe changed")
    require(all(case["forcing"][k] == v for k, v in (("period_s", 44712), ("tidal_amplitude_m", .5), ("cycles", 2), ("temperature_c", 10))), "external forcing recipe changed")
    return e


def closure(before, after, transfer, gross, name):
    before, after, transfer, gross = (finite(x, name) for x in (before, after, transfer, gross))
    scale = np.maximum(np.maximum(np.abs(before), np.abs(after)), gross)
    residual = after - before - transfer
    require(np.all(np.abs(residual) <= 1e-7 + 1e-10 * scale), f"{name}: inventory/port closure failure")
    return float(np.abs(residual).max(initial=0))


def audit_native(audits, config, arrays, times, n):
    require(isinstance(config, dict) and len(audits) == len(times) - 1, "missing midpoint audit/configuration")
    require(config["reference_level_m"] == 0 and config["horizon_s"] in (3600, 89424), "candidate reference/horizon changed")
    require(config["relative_tolerance"] == .02 and config["absolute_tolerance"] == 1e-12
            and config["norm_reference_level_m"] == .5, "candidate fixed normalization changed")
    require(config["initial_step_s"] == .5 and config["minimum_step_s"] == 1e-10
            and config["max_trials"] == 100000 and config["solver_tolerance"] == 1e-13
            and config["solver_iterations"] == 512, "candidate controller/solver recipe changed")
    require(config["elapsed_s"] == config["estimated_error_used"] == config["trials_used"] == 0, "candidate configuration is not the initial frozen configuration")
    require(config["active_faces"] == list(range(n + 1)) and config["external_ports"] == [0, 1], "candidate face/port mapping changed")
    dx = 4000 / n
    require(config["storage_m2"] == [500 * dx] * n and config["area_m2"] == [20000] * (n + 1)
            and config["distance_m"] == [dx / 2] + [dx] * (n - 1) + [dx / 2]
            and config["depth_m"] == [40] * n and config["gravity"] == 9.81
            and config["external_nodes"] == 2
            and config["edges"] == [[n, 0]] + [[i, i + 1] for i in range(n - 1)] + [[n - 1, n + 1]], "candidate fixed graph differs from declared channel")
    close(config["norm_scale"], math.sqrt(9.81 * 500 * 4000) * .5, "fixed candidate norm")
    close(config["total_error_budget"], .02 * config["norm_scale"] + 1e-12, "fixed candidate budget")
    cumulative = 0.
    trials = 0
    maximum = 0.
    for i, row in enumerate(audits):
        require(json_finite(row), "nonfinite candidate audit")
        require(row["start_s"] == times[i] and row["end_s"] == times[i + 1], "candidate audit clock mismatch")
        for key in ("trials", "accepted_half_steps", "rejected_error", "rejected_depth", "rejected_donor", "linear_solves", "successful_linear_iterations"):
            require(isinstance(row[key], int) and row[key] >= 0, "candidate audit count invalid")
        require(row["accepted_half_steps"] > 0 and row["accepted_half_steps"] % 2 == 0, "candidate halves invalid")
        require(row["trials"] == row["accepted_half_steps"] // 2 + row["rejected_error"] + row["rejected_depth"] + row["rejected_donor"], "candidate trial counts do not reconcile")
        require(row["accepted_half_steps"] == arrays["substeps"][i], "native accepted half-step count differs")
        trials += row["trials"]
        cumulative += row["estimated_error"]
        require(row["estimated_error"] >= 0 and row["backward_error_max"] <= config["solver_tolerance"], "candidate estimate/solve residual invalid")
        require(all(row[k] >= 0 for k in ("backward_error_max", "water_residual_max_m3", "momentum_residual_max_ms", "energy_work_residual_max")), "candidate residuals must be nonnegative")
        close(row["total_estimated_error"], cumulative, "candidate cumulative estimate", atol=1e-12, rtol=1e-10)
        require(cumulative <= config["total_error_budget"] * (1 + 64 * np.finfo(float).eps), "candidate exceeded fixed budget")
        require(trials <= config["max_trials"], "candidate exceeded horizon trial budget")
        signed, positive, negative = (finite(row[k], k) for k in ("face_amount_m3", "face_positive_m3", "face_negative_m3"))
        require(signed.shape == (n + 1,) and positive.shape == signed.shape and negative.shape == signed.shape, "candidate face array shape")
        require(np.all(positive >= 0) and np.all(negative >= 0), "negative gross face amount")
        close(signed, positive - negative, "signed/gross face identity", atol=1e-7, rtol=1e-10)
        port = arrays["port_amounts"][i, :, 0]
        close(np.array([positive[0], negative[0], negative[-1], positive[-1]]), port[:, :2].ravel(), "candidate gross port water", atol=1e-7, rtol=1e-10)
        v = arrays["gate_volume_m3"][:, :, 0]
        maximum = max(maximum, closure(v[i], v[i + 1], signed[:-1] - signed[1:], positive[:-1] + negative[:-1] + positive[1:] + negative[1:], "candidate per-cell water"))
        require(row["last_half_duration_s"] > 0 and row["last_half_start_s"] >= times[i], "candidate last-half clock invalid")
        close(row["last_half_start_s"] + row["last_half_duration_s"], times[i + 1], "candidate last-half endpoint", atol=1e-9, rtol=1e-14)
        fraction = (row["last_half_start_s"] + row["last_half_duration_s"] / 2 - times[i]) / (times[i + 1] - times[i])
        basin_levels = arrays["basin_volume_m3"][i:i + 2, :, 0] / np.array([20e6, 80e6]) - 40
        expected_heads = basin_levels[0] + fraction * (basin_levels[1] - basin_levels[0])
        # The accepted finite-owner endpoint differs from the iterated guess by
        # at most its unchanged level stopping tolerance.
        close(row["last_midpoint_head_m"], expected_heads, "last midpoint boundary heads", atol=1e-8 + 1e-12, rtol=0)
        eta = (arrays["gate_volume_m3"][i:i + 2, :, 0] / dx - 20000) / 500
        u = arrays["gate_face_velocity_ms"][i:i + 2, :, 0]
        energy = .5 * (9.81 * 500 * dx * np.sum(eta * eta, axis=1)
                       + np.sum(20000 * np.asarray(config["distance_m"]) * u * u, axis=1))
        close([row["energy_before"], row["energy_after"]], energy, "candidate endpoint energy", atol=1e-8, rtol=1e-9)
    return {"trials": trials, "estimated_error": cumulative, "fixed_budget": config["total_error_budget"], "maximum_cell_water_residual_m3": maximum}


def audit_dye(declaration, a, result, audits, safeguards, identity, method):
    require(declaration["method"] == method and result["method"] == method and result["id"] == identity, "dye method/identity mismatch")
    case = declaration["case"]
    e = dye_recipe(case, identity)
    t = clock(a["time_s"], e["duration"], e["interval"], result)
    nt, nc, ns = len(t), len(case["cell_lengths_m"]), len(t) - 1
    require(result["accepted_exchanges"] == ns, "accepted exchange count differs")
    gate = np.stack([shaped(a, "gate_" + k, (nt, nc, 1)) for k in STATE_KEYS], axis=-1)
    basin = np.stack([shaped(a, "basin_" + k, (nt, 2, 1)) for k in STATE_KEYS], axis=-1)
    require(np.all(gate >= 0) and np.all(basin >= 0), "negative raw inventory")
    require(np.all(gate[..., 0] > 0) and np.all(basin[..., 0] > 0), "exhausted raw water")
    port = shaped(a, "port_amounts", (ns, 2, 1, 6))
    external = shaped(a, "external_amounts", (ns, 2, 1, 3))
    require(np.all(port >= 0), "negative gross port transfer")
    for key in ("gate_face_velocity_ms", "gate_face_flow_m3s"):
        shaped(a, key, (nt, nc + 1, 1))
        require(np.all(a[key][0] == 0), "initial face state must be still")
    totals = shaped(a, "native_totals", (nt, 3))
    rawtotals = gate.sum(axis=(1, 2))
    close(totals, rawtotals, "native totals vs raw inventory", atol=1e-7, rtol=1e-10)
    residual = shaped(a, "coupling_residual", (ns, 4))
    require(np.all(residual >= 0) and np.all(residual <= np.array(list(LIMITS.values()))), "owner stopping residual exceeded")
    for key in ("iterations", "substeps", "guess_retractions"):
        count = shaped(a, key, (ns,))
        require(np.all(count == np.floor(count)) and np.all(count >= (0 if key == "guess_retractions" else 1)), f"invalid {key}")
    require(np.all(a["iterations"] <= 40), "owner iteration limit exceeded")
    require(len(safeguards) == ns, "safeguard coverage differs")
    for i, rows in enumerate(safeguards):
        require(sum(r["previous_guess"] != r["new_guess"] for r in rows) == a["guess_retractions"][i], "guess retraction count differs")
        for row in rows:
            require(1 <= row["iteration"] <= a["iterations"][i] and row["port"] in (0, 1)
                    and row["layer"] == 0 and row["component"] in (1, 2)
                    and row["candidate"] < 0 and row["previous_guess"] >= 0 and row["new_guess"] == 0, "invalid safeguard record")
    initial_gate_volume = np.full((nc, 1), e["dx"] * 500 * 40.)
    close(gate[0, ..., 0], initial_gate_volume, "initial gate water")
    close(basin[0, ..., 0], np.array([[20e6 * 40], [80e6 * 40]]), "initial owner water")
    at = (np.arange(nc) + .5) / nc
    release = ((at >= .375) & (at < .625)).astype(float)
    release = release[:, None] * (e["release"] / release.sum())
    close(gate[0, ..., 2], release + initial_gate_volume * e["constant"], "initial gate dye")
    close(basin[0, ..., 2], basin[0, ..., 0] * e["constant"], "initial owner dye")
    concentration = {}
    for name, values in (("channel", gate), ("owners", basin)):
        concentration[name + "_salt_mass_residual_psum3"] = close(values[..., 1], 30 * values[..., 0], name + " homogeneous salt", atol=1e-7, rtol=1e-10)
        if identity in ("still", "constant"):
            concentration[name + "_constant_dye_mass_residual_kg"] = close(values[..., 2], e["constant"] * values[..., 0], name + " constant dye", atol=1e-12, rtol=1e-10)
    if identity == "zero":
        require(np.all(gate[..., 2] == 0) and np.all(basin[..., 2] == 0)
                and np.all(port[..., 4:] == 0) and np.all(external[..., 2] == 0), "zero-dye control is not exactly zero")
    expected_external = np.zeros_like(external)
    if identity != "still":
        for i in range(ns):
            dv = 80e6 * .5 * (math.sin(2 * math.pi * t[i + 1] / 44712) - math.sin(2 * math.pi * t[i] / 44712))
            sal = 30 if dv >= 0 else basin[i, 1, 0, 1] / basin[i, 1, 0, 0]
            dye = e["constant"] if dv >= 0 else basin[i, 1, 0, 2] / basin[i, 1, 0, 0]
            expected_external[i, 1, 0] = (dv, dv * sal, dv * dye)
    close(external, expected_external, "independent prescribed external amounts", atol=1e-7, rtol=1e-10)
    incoming, outgoing = port[..., ::2], port[..., 1::2]
    net = incoming - outgoing
    gross = incoming + outgoing
    closure_report = {}
    for q, unit in enumerate(QUANTITIES):
        closure_report[unit] = {
            "channel": closure(rawtotals[:-1, q], rawtotals[1:, q], net[..., q].sum(axis=(1, 2)), gross[..., q].sum(axis=(1, 2)), "channel " + unit),
            "bay": closure(basin[:-1, 0, 0, q], basin[1:, 0, 0, q], external[:, 0, 0, q] - net[:, 0, 0, q], np.abs(external[:, 0, 0, q]) + gross[:, 0, 0, q], "bay " + unit),
            "coast": closure(basin[:-1, 1, 0, q], basin[1:, 1, 0, q], external[:, 1, 0, q] - net[:, 1, 0, q], np.abs(external[:, 1, 0, q]) + gross[:, 1, 0, q], "coast " + unit),
            "whole": closure(rawtotals[:-1, q] + basin[:-1, ..., q].sum(axis=(1, 2)), rawtotals[1:, q] + basin[1:, ..., q].sum(axis=(1, 2)), external[..., q].sum(axis=(1, 2)), np.abs(external[..., q]).sum(axis=(1, 2)), "whole " + unit)}
    if method == "midpoint":
        require(declaration["configuration"]["horizon_s"] == e["duration"], "candidate horizon differs from declared case")
    native = audit_native(audits, declaration["configuration"], a, t, nc) if method == "midpoint" else None
    if method == "default":
        require(audits == [] and declaration["configuration"] is None, "default unexpectedly configured candidate")
    return {"maximum_closure_residuals": closure_report, "concentration_checks": concentration,
            "native_audit": native, "final_owner_inventory": {name: values.tolist() for name, values in zip(OWNERS, np.vstack((basin[-1, :, 0], rawtotals[-1])), strict=True)},
            "maximum_coupling_residual": residual.max(axis=0).tolist() if ns else [0.] * 4,
            "guess_retractions": int(a["guess_retractions"].sum())}


def common_times(a, b):
    x, y = finite(a["time_s"], "paired time"), finite(b["time_s"], "paired time")
    require(x.ndim == y.ndim == 1 and len(x) and len(y) and np.all(np.diff(x) > 0) and np.all(np.diff(y) > 0), "paired clocks must be unique and ordered")
    common, ia, ib = np.intersect1d(x, y, return_indices=True)
    require(len(common) and common[0] == 0, "no exact initial common support")
    return common, ia, ib


def difference_summary(values):
    v = finite(values, "difference")
    require(v.size > 0, "empty difference support")
    return {"exact_equal": bool(np.all(v == 0)), "mean_signed": float(v.mean()),
            "final_signed": v[-1].tolist(), "rms": float(np.sqrt(np.mean(v * v))),
            "maximum_absolute": float(np.max(np.abs(v)))}


def compare_dye(a, b):
    """Always b minus a. No mixed-unit scalar or cross-grid cell mapping."""
    t, ia, ib = common_times(a, b)
    out = {"common_times": len(t), "first_time_s": float(t[0]), "last_time_s": float(t[-1]),
           "left_states": len(a["time_s"]), "right_states": len(b["time_s"]),
           "owners": {}, "cumulative_ports": {}}
    for q, (key, unit) in enumerate(zip(STATE_KEYS, QUANTITIES, strict=True)):
        out["owners"][unit] = {}
        for owner, index in (("bay", 0), ("coast", 1), ("channel", None)):
            va = a["gate_" + key].sum(axis=(1, 2)) if index is None else a["basin_" + key][:, index].sum(axis=1)
            vb = b["gate_" + key].sum(axis=(1, 2)) if index is None else b["basin_" + key][:, index].sum(axis=1)
            out["owners"][unit][owner] = difference_summary(vb[ib] - va[ia])
        out["cumulative_ports"][unit] = {}
        for p, owner in enumerate(("bay", "coast")):
            for d, direction in enumerate(("into_channel", "out_of_channel")):
                def cumulative(z):
                    return np.concatenate(([0.], np.cumsum(z["port_amounts"][:, p, :, 2 * q + d].sum(axis=1))))
                out["cumulative_ports"][unit][owner + "_" + direction] = difference_summary(cumulative(b)[ib] - cumulative(a)[ia])
    if a["gate_volume_m3"].shape[1:] == b["gate_volume_m3"].shape[1:]:
        out["same_layout_fields"] = {key: difference_summary(b[key][ib] - a[key][ia]) for key in
                                     ("gate_volume_m3", "gate_salt_psum3", "gate_dye_kg", "gate_face_velocity_ms", "gate_face_flow_m3s")}
    return out


def cohort(root, identities):
    directories = sorted(p.name for p in root.iterdir() if p.is_dir())
    require(directories == sorted(identities), "case directories differ from declared cohort")
    rows = read_json(root / "results.json")
    require(isinstance(rows, list) and len(rows) == len(identities), "root results cohort count differs")
    found = []
    for r in rows:
        identity = r.get("id")
        if identity is None and "dx_m" in r:
            identity = f"mode-dx{r['dx_m']}-dt{r['exchange_s']}"
        found.append(identity)
    require(len(set(found)) == len(found) and set(found) == set(identities), "duplicate/missing root case identities")
    return dict(zip(found, rows, strict=True))


def audit_all(roots):
    cases, raw, errors, files = [], {}, [], []
    for family, method in itertools.product(("mode", "dye"), ("default", "midpoint")):
        root = Path(roots[(family, method)])
        identities = MODE_IDS if family == "mode" else DYE_IDS
        try:
            summary = cohort(root, identities)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{family}/{method} cohort: {exc}")
            summary = {}
        for identity in identities:
            folder = root / identity
            record = {"family": family, "method": method, "id": identity, "passed": False}
            try:
                for name in ("harness-failure.json",):
                    require(not (folder / name).exists(), "preserved harness setup/check failure")
                declaration, result = read_json(folder / "declaration.json"), read_json(folder / "results.json")
                require(identity in summary and summary[identity] == result, "root/per-case result disagree")
                with np.load(folder / "witness.npz", allow_pickle=False) as z:
                    arrays = {key: z[key] for key in z.files}
                if family == "mode":
                    checks = audit_mode(declaration, arrays, result, identity, method)
                else:
                    checks = audit_dye(declaration, arrays, result, read_json(folder / "audits.json"), read_json(folder / "safeguards.json"), identity, method)
                raw[(family, method, identity)] = arrays
                record.update(status=result["status"], accepted_until_s=result["accepted_until_s"], checks=checks,
                              failures=result["failures"], passed=result["status"] == "complete")
                if not record["passed"]:
                    errors.append(f"{family}/{method}/{identity}: retained refused prefix")
            except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
                record["error"] = f"{type(exc).__name__}: {exc}"
                errors.append(f"{family}/{method}/{identity}: {record['error']}")
            for path in sorted(folder.glob("*")):
                if path.is_file():
                    files.append({"family": family, "method": method, "path": identity + "/" + path.name, "bytes": path.stat().st_size, "sha256": digest(path)})
            cases.append(record)
    pairs, sensitivity, passivity, modes = [], [], [], []
    def pair(left, right, destination, label):
        row = {"left": list(left), "right": list(right), "difference": "right minus left", "label": label}
        if left in raw and right in raw:
            row["checks"] = compare_dye(raw[left], raw[right])
        else:
            row["unavailable"] = "missing, malformed or unaudited raw case; not silently omitted"
        destination.append(row)
    for identity in DYE_IDS:
        pair(("dye", "default", identity), ("dye", "midpoint", identity), pairs, "method")
    for method in ("default", "midpoint"):
        for left, right in itertools.combinations(DYE_IDS[:5], 2):
            pair(("dye", method, left), ("dye", method, right), sensitivity, "all primary dt/dx combinations")
        left, right = ("dye", method, "tide-dx500-dt60"), ("dye", method, "zero")
        pair(left, right, passivity, "coupled zero dye diagnostic, stopping criterion includes dye")
        if left in raw and right in raw:
            a, b = raw[left], raw[right]
            t, ia, ib = common_times(a, b)
            # Prefix cumulative counts use exact state times; last residual has four distinct units.
            passivity[-1]["iterations"] = difference_summary(np.r_[0, np.cumsum(b["iterations"])][ib] - np.r_[0, np.cumsum(a["iterations"])][ia])
            passivity[-1]["accepted_residuals"] = {"units": list(LIMITS), "limits": list(LIMITS.values()),
                                                   "left_max": a["coupling_residual"].max(axis=0).tolist() if len(a["coupling_residual"]) else None,
                                                   "right_max": b["coupling_residual"].max(axis=0).tolist() if len(b["coupling_residual"]) else None}
    for identity in MODE_IDS:
        left, right = ("mode", "default", identity), ("mode", "midpoint", identity)
        row = {"id": identity, "difference": "midpoint minus default"}
        if left in raw and right in raw:
            a, b = raw[left], raw[right]
            t, ia, ib = common_times(a, b)
            row.update(time_s=t.tolist(), relative_error_difference=(b["relative_error"][ib] - a["relative_error"][ia]).tolist(),
                       eta_m=difference_summary(b["eta_m"][ib] - a["eta_m"][ia]), velocity_ms=difference_summary(b["velocity_ms"][ib] - a["velocity_ms"][ia]))
        else:
            row["unavailable"] = "missing or unaudited raw case"
        modes.append(row)
    return {"schema": 1, "passed": not errors and len(cases) == 28, "errors": errors, "cases": cases,
            "method_pairs": pairs, "all_primary_sensitivity_pairs": sensitivity, "zero_dye_diagnostics": passivity,
            "mode_pairs": modes, "source_files": files,
            "scope": "Independent raw reconstruction; sensitivities are not improvement gates. Coupled zero-dye hydraulics may differ through iteration termination."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for family, method in itertools.product(("mode", "dye"), ("default", "midpoint")):
        parser.add_argument(f"--{family}-{method}", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, help="write a new JSON receipt; refuses overwrite")
    args = parser.parse_args()
    roots = {(f, m): getattr(args, f + "_" + m) for f, m in itertools.product(("mode", "dye"), ("default", "midpoint"))}
    result = audit_all(roots)
    result["auditor_sha256"] = digest(Path(__file__))
    result["audit_plan_sha256"] = digest(Path(__file__).with_name("AUDIT-BLOCK-PLAN.md"))
    text = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.receipt:
        with args.receipt.open("x", encoding="utf-8") as stream:
            stream.write(text)
    else:
        print(text, end="")
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
