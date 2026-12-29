"""Development-only comparison of fixed free-surface modes, after hydraulic checks."""

import json
from pathlib import Path

import numpy as np

from harmonic import OMEGA
from harness import BOUT, TARGETS, save


def phase(r):
    return np.exp(-1j * OMEGA * 60 * r["delay_from_mouth_min"]) * r["amplitude_m"]


def col(r):
    return complex(r["real"], r["imag"])


def compare(obs, calc, base):
    checks = {}
    rows = []
    for site in TARGETS:
        if site == base:
            continue
        ref = phase(obs[site]) / phase(obs[base])
        pred = calc[site]
        rms = abs(pred - ref) * obs[base]["amplitude_m"] / np.sqrt(2.0)
        checks[site] = {
            "rms_m": rms,
            "gain": abs(pred),
            "measured_gain": abs(ref),
            "lag_min": -np.angle(pred) / OMEGA / 60,
            "measured_lag_min": -np.angle(ref) / OMEGA / 60,
            "delay_error_min": -np.angle(pred / ref) / OMEGA / 60,
        }
        rows.append(rms)
    return {"points": checks, "mean_m": np.mean(rows)}


def check(a, b):
    all_rows = {}
    for name in ("relative_to_entrance", "relative_to_roompot"):
        row = {}
        for site, r in a[name].items():
            fine = col(r)
            coarse = col(b[name][site])
            gain = abs(coarse / fine) - 1
            lag = -np.angle(coarse / fine) / OMEGA / 60
            row[site] = {
                "coarse_over_fine_relative_gain": gain,
                "coarse_minus_fine_min": lag,
                "stable": bool(abs(gain) < 0.05 and abs(lag) < 5),
            }
        all_rows[name] = row
    return all_rows


def main():
    historical = json.loads(Path("propagation.json").read_bytes())
    ref = {
        "current": historical["continuous-current"],
        "geometry": historical["continuous-geometry"],
    }
    axis = json.loads(Path("axis-continuous-300.json").read_bytes())
    ref.update({k: v["propagation"] for k, v in axis.items()})
    fine = json.loads(Path("harmonic-100.json").read_bytes())["response"]
    coarse = json.loads(Path("harmonic-200.json").read_bytes())["response"]
    evidence = {}
    for name, a in fine.items():
        b = coarse[name]
        sensitivity = check(a, b)
        conservative = all(
            z["conservation"]["admissible"] and z["converged"] for z in (a, b)
        )
        accepted = conservative and all(
            row["stable"] for cases in sensitivity.values() for row in cases.values()
        )
        evidence[name] = {
            "admissible": accepted,
            "passes_equations": conservative,
            "sensitivity": sensitivity,
        }
    contrast = {}
    for method in ("joint", "single"):
        obs = ref["current"][method]["measured"]
        for base, column in [
            (BOUT, "relative_to_entrance"),
            (TARGETS[0], "relative_to_roompot"),
        ]:
            results = {}
            for name, m in ref.items():
                branch = m[method]["modeled"]
                calc = {k: phase(branch[k]) / phase(branch[base]) for k in TARGETS}
                results[name] = compare(obs, calc, base)
            for dx, study in ((100, fine), (200, coarse)):
                for name, a in study.items():
                    if base == BOUT and a["condition"] == "open":
                        continue
                    calc = {k: col(r) for k, r in a[column].items()}
                    results[f"{name}_{dx}"] = compare(obs, calc, base)
            contrast[f"{method}_{column}"] = results
    save(
        "harmonic-comparison", {"equations_and_mesh": evidence, "comparison": contrast}
    )
    for k, v in evidence.items():
        print(k, v["admissible"])
    for k, v in contrast.items():
        if k.startswith("joint"):
            print(k, {n: round(float(r["mean_m"]), 3) for n, r in v.items()})


if __name__ == "__main__":
    main()
