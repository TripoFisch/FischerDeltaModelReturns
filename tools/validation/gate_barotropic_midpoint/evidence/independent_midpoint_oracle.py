"""Independent closed-form modal and prescribed-boundary midpoint oracles.

No imports from the proposed solver, producer or scorer. Fixed coefficients
only; this is an algebra check, not a nonlinear hydraulic validation.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np


def cayley(omega, h):
    z = h * omega / 2
    return np.array([[1 - z*z, h], [-h * omega*omega, 1 - z*z]]) / (1 + z*z)


def kick_drift(omega, h):
    return np.array([[1 - h*h*omega*omega, h], [-h*omega*omega, 1.]])


def main():
    modal = []
    for omega in (0.1, 1., 3.):
        steps = np.array([1., 1.9]) / omega
        energy = np.diag([omega*omega, 1.])
        midpoint, old = np.eye(2), np.eye(2)
        defects = []
        for h in steps:
            step = cayley(omega, h)
            defects.append(float(np.max(np.abs(step.T @ energy @ step - energy))))
            midpoint, old = step @ midpoint, kick_drift(omega, h) @ old
        product_defect = float(np.max(np.abs(midpoint.T @ energy @ midpoint - energy)))
        expected_angle = float(sum(2*np.arctan(steps*omega/2)))
        observed_angle = float(np.max(np.angle(np.linalg.eigvals(midpoint))))
        assert product_defect <= 1e-13 * np.max(np.diag(energy))
        assert abs(expected_angle-observed_angle) < 1e-14
        modal.append({"omega": omega, "steps": steps.tolist(), "step_energy_defects": defects,
                      "product_energy_defect": product_defect,
                      "midpoint_radius": float(max(abs(np.linalg.eigvals(midpoint)))),
                      "kick_drift_radius": float(max(abs(np.linalg.eigvals(old)))),
                      "midpoint_unwrapped_phase": expected_angle,
                      "exact_unwrapped_phase": float(sum(steps)*omega),
                      "phase_error": expected_angle-float(sum(steps)*omega)})
    boundary = []
    # One internal store, one prescribed external level; outward face positive.
    # B_I=-1, B_E=+1. A is face area; M is surface storage area.
    g, m, a, d = 9.81, 62500., 20000., 125.
    eta, u, exterior = .01, .002, .02
    for h in (5., 17., 53.):
        middle = (m*eta - h*a*u/2 + h*h*g*a*exterior/(4*d)) / (m+h*h*g*a/(4*d))
        unew = u - h*g*(exterior-middle)/d
        enew = 2*middle-eta
        umid = (u+unew)/2
        before = (g*m*eta*eta + a*d*u*u)/2
        after = (g*m*enew*enew + a*d*unew*unew)/2
        work = -h*g*a*umid*exterior
        outward_water = h*a*umid
        water_defect = m*(enew-eta)+outward_water
        work_defect = after-before-work
        assert abs(water_defect) < 1e-9
        assert abs(work_defect) < 1e-9
        boundary.append({"h": h, "eta_mid": middle, "eta_new": enew,
                         "u_mid": umid, "u_new": unew, "energy_before": before,
                         "energy_after": after, "boundary_work": work,
                         "energy_work_defect": work_defect, "outward_water": outward_water,
                         "water_defect": water_defect})
    receipt = {"created_at_utc": datetime.now(timezone.utc).isoformat(),
               "scope": "Independent fixed-coefficient algebra, not native outcomes or observed skill",
               "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "modal": modal, "prescribed_boundary": boundary}
    output = Path(__file__).with_name("independent-midpoint-oracle.json")
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(receipt, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
