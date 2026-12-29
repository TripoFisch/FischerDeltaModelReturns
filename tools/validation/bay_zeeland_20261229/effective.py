"""Use 17,550 m² effective area once (RWS Veilig Getij I, section 3.1)."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
from barrier import CASES, WIDTH, Opening
from fdmr_py import gate_device_flow

import harmonic
from harness import BOUT, ROOT, TARGETS, save
from sections import variants
from transfer import check, col, compare
from trials import suite

AREA = 17550.0
EFFECTIVE = Opening(WIDTH, AREA, 1.0, 1.0)


def native_law():
    gate = {}
    EFFECTIVE.configure(gate)
    w, s, c, h = [
        gate[key] for key in ("width_m", "sill", "open_coef", "open_height_m")
    ]
    assert w == 62 * 39.5 and c == 1 and abs(s + h - 1.0) < 1.0e-10
    spec = (0, w, s, h, 1.0, c, c, 1.0, 1.0)
    pairs = {}
    for a, b in [(0.5, 0.1), (0.0, -0.6), (1.7, 1.1), (-1.0, -1.4), (-1.5, -0.5)]:
        q = (
            (AREA + w * min(1.0, max(a, b)))
            * np.sign(a - b)
            * np.sqrt(2 * 9.81 * abs(a - b))
        )
        value = gate_device_flow(spec, a, b)
        error = max(abs(value - q), abs(value + gate_device_flow(spec, b, a)))
        assert error < 1.0e-8
        pairs[f"{a}/{b}"] = {"computed": value, "explicit": q, "error_both": error}
    return {"gate": gate, "stage_pairs": pairs}


def modes():
    results = {}
    for dx in (100, 200):
        grid = harmonic.mesh(dx)
        grid.aperture *= AREA / grid.aperture.sum()
        assert abs(grid.aperture.sum() - AREA) < 1.0e-6
        data = {}
        with patch.object(harmonic, "COEF", 1.0):
            for formula in ("fixed", "scalar", "vector"):
                record, eta = harmonic.solve(grid, "pressure", formula)
                np.savez_compressed(
                    ROOT / f"harmonic-{dx}-effective_{formula}.npz",
                    wet=grid.wet,
                    tide=eta,
                )
                data[formula] = record
        results[dx] = {"mesh": grid.summarize(), "response": data}
    return results


def diagnostic(results):
    contrasts = {}
    historical = json.loads(Path("propagation.json").read_bytes())["continuous-current"]
    for kind in ("fixed", "scalar", "vector"):
        fine = results[100]["response"][kind]
        coarse = results[200]["response"][kind]
        sensitivity = check(fine, coarse)
        healthy = all(
            z["conservation"]["admissible"] and z["converged"] for z in (fine, coarse)
        )
        healthy = healthy and all(
            r["stable"] for rows in sensitivity.values() for r in rows.values()
        )
        errors = {}
        for boundary, column in (
            (BOUT, "relative_to_entrance"),
            (TARGETS[0], "relative_to_roompot"),
        ):
            for method in ("joint", "single"):
                obs = historical[method]["measured"]
                for dx, case in ((100, fine), (200, coarse)):
                    calc = {k: col(r) for k, r in case[column].items()}
                    errors[f"{dx}_{method}_{column}"] = compare(obs, calc, boundary)
        print(
            kind,
            healthy,
            errors["100_joint_relative_to_entrance"]["mean_m"],
            flush=True,
        )
        contrasts[kind] = {
            "admissible": healthy,
            "sensitivity": sensitivity,
            "comparison": errors,
        }
    return contrasts


if __name__ == "__main__":
    law = native_law()
    data = modes()
    save(
        "effective-harmonic",
        {"law": law, "solutions": data, "checks": diagnostic(data)},
    )
    tests = {"original": None, "whole": variants()[0]["whole"]}
    with patch.dict(CASES, {"effective": EFFECTIVE}):
        suite("effective", tests, gates=("effective",))
