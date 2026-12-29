"""Manufactured checks of the time integrator without field readings."""

from types import SimpleNamespace

import numpy as np
from scipy import sparse

from coastmesh import LEV, Fields
from harness import save
from pressure import G, Step, head_law, operator


def ideal():
    S = 10000.0
    h = 5.0
    dx = 100.0
    Af = h * dx
    wire = SimpleNamespace(
        storage=np.full(2, S),
        dx=dx,
        area=np.array([Af]),
        a=np.array([0]),
        b=np.array([1]),
        incidence=sparse.csc_matrix([[1.0], [-1.0]]),
        portals=np.array([0, 1]),
    )
    curve = (h + LEV[:, None]) * np.full((1, 2), S)
    fields = Fields(wire, curve, np.zeros(1), 0)
    dt = 0.1
    mats = Step(fields, dt, 0.5)
    z = np.array([0.1, -0.1])
    q = np.zeros(1)
    dx0 = np.zeros(2)
    incoming = dx0.copy()
    volume = fields.volume(z)
    rate = np.sqrt(2.0 * G * h) / dx
    freq = 2.0 * np.arctan(0.5 * rate * dt) / dt
    peak_energy = 0.0
    peak_error = 0.0
    max_error = 0.0
    peak_mass = 0.0
    for i in range(1, 2001):
        z, q, incoming, dx0, volume, _net, gross, _, _ = mats.advance(
            z, q, incoming, dx0, volume, 0.0, None, False
        )
        energy = 0.5 * (G * S * np.sum(z**2) + dx * np.sum(q**2) / Af)
        peak_mass = max(peak_mass, gross)
        peak_energy = max(peak_energy, abs(energy / (G * S * 0.01) - 1.0))
        expected = 0.10 * np.cos(freq * dt * i) * np.array([1.0, -1.0])
        peak_error = max(peak_error, abs(z - expected).max())
        max_error = max(max_error, abs(z[0] - 0.10 * np.cos(rate * dt * i)))
    assert (
        peak_mass < 1.0e-6
        and peak_error < 1.0e-10
        and peak_energy < 1.0e-9
        and max_error < 2.0e-5
    )
    return {
        "frequency_continuous_rad_per_s": rate,
        "frequency_discrete_rad_per_s": freq,
        "steps": 2000,
        "max_energy_relative": peak_energy,
        "max_mass_m3": peak_mass,
        "max_stage_error_to_discrete_m": peak_error,
        "max_stage_error_to_continuous_m": max_error,
    }


def tests(dx, cut):
    mats = operator(dx, cut, 300)
    grid = mats.fields.grid
    z = np.full(len(grid.storage), 0.4)
    q = np.zeros(len(grid.area))
    incoming = np.zeros(len(grid.portals))
    change = np.zeros_like(z)
    water = mats.fields.volume(z)
    data = {}
    for gate in ("current", "geometry", "effective"):
        law = head_law(grid, gate)
        new = mats.advance(z, q, incoming, change, water, 0.4, law, True)
        assert (
            abs(new[0] - z).max() < 1.0e-9
            and abs(new[1]).max() < 1.0e-8
            and abs(new[2]).max() < 1.0e-8
        )
        base, w, cap, c = law
        worst = 0.0
        for sea in (-0.8, 1.2):
            trial = mats.advance(z, q, incoming, change, water, sea, law, True)
            inside = trial[0][grid.portals]
            opening = base + w * np.minimum(cap, np.maximum(sea, inside))
            check = (
                c * opening * np.sign(sea - inside) * np.sqrt(2 * G * abs(sea - inside))
            )
            ratio = abs(check - trial[2]).max() / abs(check).max()
            worst = max(worst, ratio)
            assert ratio < 1.0e-6 and np.min((sea - inside) * trial[2]) >= -1.0e-7
        data[gate] = {
            "explicit_gate_relative_residual": worst,
            "rest_absolute_stage_change": abs(new[0] - z).max(),
        }
    return data


if __name__ == "__main__":
    result = {"standing_wave": ideal()}
    for dx, cut in [(200, 0), (200, 3), (200, 4), (100, 3)]:
        result[f"{dx}-{cut}"] = tests(dx, cut)
        print(dx, cut, "pass", flush=True)
    save("pressure-tests", result)
