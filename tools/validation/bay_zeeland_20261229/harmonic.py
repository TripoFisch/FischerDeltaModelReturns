"""Conservative free-surface response of the Eastern Scheldt at the M2 frequency."""

import numpy as np
from geometry import CHANNELS
from scipy import sparse
from scipy.sparse.linalg import spsolve

from harness import ROOT, TARGETS, save
from wavegrid import mesh

OMEGA = 2 * np.pi / (12.4206 * 3600)
AMPLITUDE = 1.4
GRAVITY = 9.81
N = 0.026
COEF = 0.82
FACTOR = 8.0 / (3.0 * np.pi)
SPEED_MIN = 0.001


def step(grid, condition, face, opening):
    g = grid
    alpha = FACTOR * GRAVITY * N**2 * face / g.depth ** (4 / 3)
    conductance = GRAVITY * g.area / g.dx / (1j * OMEGA + alpha)
    # Each face enters its two adjoining volumes with opposite signs.
    diag = sparse.diags(1j * OMEGA * g.storage, format="csc")
    faces = g.incidence @ sparse.diags(conductance) @ g.incidence.T
    matrix = diag + faces
    p = g.portals
    if condition == "open":
        free = np.ones(len(g.storage), dtype=bool)
        free[p] = False
        rhs = -matrix[:, p] @ np.full(len(p), AMPLITUDE)
        eta = np.full(len(g.storage), complex(AMPLITUDE))
        eta[free] = spsolve(
            matrix[free, :][:, free], rhs[free], permc_spec="MMD_AT_PLUS_A"
        )
        q = (matrix @ eta)[p]
    elif condition == "pressure":
        k = 2 * GRAVITY * COEF**2 * g.aperture / (FACTOR * opening)
        bc = np.zeros_like(g.storage, dtype=float)
        bc[p] = k
        eta = spsolve(
            matrix + sparse.diags(bc), bc * AMPLITUDE, permc_spec="MMD_AT_PLUS_A"
        )
        q = k * (AMPLITUDE - eta[p])
    else:
        raise ValueError(condition)
    flow = conductance * (eta[g.a] - eta[g.b])
    return eta, q, flow


def relative(a, b):
    return np.linalg.norm(a - b) / np.linalg.norm(b)


def iterate(grid, condition, formula):
    gate = np.full_like(
        grid.aperture, OMEGA * AMPLITUDE * grid.storage.sum() / grid.aperture.sum()
    )
    face = np.ones_like(grid.area)
    for count in range(1, 71):
        eta, q, flow = step(grid, condition, face, gate)
        if formula == "fixed":
            return eta, q, flow, count, 0.0, 0.0
        v = flow / grid.area
        U = np.abs(v)
        if formula == "vector":
            U = np.hypot(U, np.abs(grid.hood @ v))
        elif formula != "scalar":
            raise ValueError(formula)
        U = np.maximum(SPEED_MIN, U)
        V = np.maximum(SPEED_MIN, np.abs(q / grid.aperture))
        f = relative(face, U)
        w = relative(gate, V) if condition == "pressure" else 0.0
        if max(f, w) < 1.0e-5:
            break
        face += 0.55 * (U - face)
        gate += 0.55 * (V - gate)
    return eta, q, flow, count, f, w


def conservation(g, eta, q, flow):
    # Diagnostics assembled from velocities independently of sparse-system residuals.
    residual = 1j * OMEGA * g.storage * eta
    np.add.at(residual, g.a, flow)
    np.add.at(residual, g.b, -flow)
    residual[g.portals] -= q
    exchange = abs(q).sum()
    gain = 0.5 * 1000 * GRAVITY
    incoming = gain * (AMPLITUDE * q.sum()).real
    gate = gain * ((AMPLITUDE - eta[g.portals]) * q.conj()).real
    bed = gain * ((eta[g.a] - eta[g.b]) * flow.conj()).real
    error = abs(incoming - gate.sum() - bed.sum()) / abs(incoming)
    defect = abs(residual).sum() / exchange
    ok = (
        incoming > 0
        and error < 1.0e-6
        and defect < 1.0e-6
        and min(gate.min(), bed.min()) >= -1.0e-5
    )
    return {
        "power_input_MW": incoming * 1.0e-6,
        "gates_MW": gate.sum() * 1.0e-6,
        "bed_MW": bed.sum() * 1.0e-6,
        "most_negative_face_w": bed.min(),
        "most_negative_gate_w": gate.min(),
        "power_relative_defect": error,
        "relative_L1_mass_defect": defect,
        "global_m3_s_defect": abs(residual.sum()),
        "largest_local_m3_s_defect": abs(residual).max(),
        "admissible": bool(ok),
    }


def response(z):
    return {
        "real": z.real,
        "imag": z.imag,
        "gain": abs(z),
        "lag_min": -np.angle(z) / OMEGA / 60,
    }


def solve(grid, condition, formula):
    eta, q, flow, n, f, w = iterate(grid, condition, formula)
    assert np.isfinite(eta).all() and np.isfinite(flow).all()
    tide = eta[grid.site]
    Q = q.sum()
    currents = {}
    for i, name in enumerate(CHANNELS):
        a = grid.arm == i
        current = q[a].sum()
        currents[name] = {
            "amplitude_m3s": abs(current),
            "share_of_net_abs": abs(current / Q),
            "lag_relative_to_net_min": -np.angle(current / Q) / OMEGA / 60,
            "net_aperture_speed_amplitude_ms": abs(current) / grid.aperture[a].sum(),
        }
    result = {
        "condition": condition,
        "formula": formula,
        "iterations": n,
        "last_channel_relative_update": f,
        "last_gate_relative_update": w,
        "converged": bool(max(f, w) < 1.0e-5),
        "conservation": conservation(grid, eta, q, flow),
        "relative_to_entrance": {
            s: response(z / AMPLITUDE) for s, z in zip(TARGETS, tide, strict=True)
        },
        "relative_to_roompot": {
            s: response(z / tide[0]) for s, z in zip(TARGETS, tide, strict=True)
        },
        "arms": currents,
        "net_amplitude_m3s": abs(Q),
        "sinusoidal_prism_m3": 2 * abs(Q) / OMEGA,
        "max_current_ms": abs(flow / grid.area).max(),
        "max_harmonic_amplitude_m": abs(eta).max(),
    }
    return result, eta


def main():
    for dx in (200, 100):
        grid = mesh(dx)
        print(grid.summarize(), flush=True)
        records = {}
        for condition in ("open", "pressure"):
            for formula in ("fixed", "scalar", "vector"):
                key = condition + "_" + formula
                record, eta = solve(grid, condition, formula)
                records[key] = record
                print(
                    dx,
                    key,
                    record["iterations"],
                    record["conservation"]["admissible"],
                    [
                        round(float(v["lag_min"]), 2)
                        for v in record["relative_to_entrance"].values()
                    ],
                    round(float(record["last_channel_relative_update"]), 8),
                    flush=True,
                )
                np.savez_compressed(
                    ROOT / f"harmonic-{dx}-{key}.npz", wet=grid.wet, tide=eta
                )
        save(f"harmonic-{dx}", {"mesh": grid.summarize(), "response": records})


if __name__ == "__main__":
    main()
