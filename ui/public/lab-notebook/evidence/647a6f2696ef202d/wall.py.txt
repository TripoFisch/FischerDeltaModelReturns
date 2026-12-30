"""Unsteady lower-half velocity response at the measured tidal frequencies."""

import json
import sys
from pathlib import Path

import bearing
import current
import numpy as np

C = np.sqrt(9.81) / 50
VISC = {"none": 1 / 3, "log": 0.4 / (8 * np.log(2) * C), "eddy": 0.4 / (6 * C)}
PERIODS = (745, 1490)


def lower(B, h, rms, minutes):
    """Harmonic departure consistent with a stress-free surface and a Robin wall."""
    if B < 1 / 3 or min(h, rms, minutes) <= 0:
        raise ValueError("Unphysical wall or current")
    x = 2j * np.pi * h / (60 * minutes * B * C * C * rms)
    if abs(x) < 1e-7:
        return 1 - 1 / (8 * B)
    q = np.sqrt(x)
    return 1 - (np.sinh(q) - 2 * np.sinh(0.5 * q)) / (
        q * np.cosh(q) + ((B - 1 / 3) * x - 1) * np.sinh(q)
    )


def harmonics(pair):
    mask = np.isfinite(pair).all(axis=1)
    if np.count_nonzero(mask) < 1076:
        raise ValueError("Insufficient coverage")
    t = 15 * np.arange(len(pair))[mask]
    design = [np.ones(len(t))]
    for minutes in PERIODS:
        q = 2 * np.pi * t / minutes
        design.extend((np.cos(q), np.sin(q)))
    coef, _, rank, _ = np.linalg.lstsq(np.array(design).T, pair[mask], rcond=None)
    if rank != len(design):
        raise ValueError("Singular constituent fit")
    return coef[1::2] - 1j * coef[2::2]


def scores(obs, mean, minutes, h, rms):
    if abs(mean) < 0.02:
        return {"supported": False, "current_m_s": abs(mean)}
    gains = {"plug": 1.0}
    for name, B in VISC.items():
        gains[name + "_steady"] = 1 - 1 / (8 * B)
        gains[name] = lower(B, h, rms, minutes)
    lead = np.angle(obs / mean) * minutes / (2 * np.pi)
    tests = {}
    for name, z in gains.items():
        pred = z * mean
        tests[name] = {
            "complex_error": abs(pred - obs),
            "lower_amplitude_m_s": abs(pred),
            "amplitude_error_m_s": abs(pred) - abs(obs),
            "magnitude_ratio": abs(z),
            "phase_error_min": np.angle(pred / obs) * minutes / (2 * np.pi),
            "advance_min": np.angle(z) * minutes / (2 * np.pi),
        }
    return {
        "supported": True,
        "current_m_s": abs(mean),
        "lower_m_s": abs(obs),
        "magnitude_ratio": abs(obs / mean),
        "advance_min": lead,
        "cases": tests,
    }


def summarize(records):
    papers = [r for r in records if r["supported"]]
    if not papers:
        return {"n": 0}
    cases = {}
    for name in papers[0]["cases"]:
        x = [p["cases"][name] for p in papers]
        cases[name] = {
            "mean_error_m_s": np.mean([v["complex_error"] for v in x]),
            "mean_abs_phase_min": np.mean([abs(v["phase_error_min"]) for v in x]),
            "mean_abs_amplitude_m_s": np.mean(
                [abs(v["amplitude_error_m_s"]) for v in x]
            ),
            "wins_vs_plug": sum(
                bool(v["complex_error"] < p["cases"]["plug"]["complex_error"])
                for v, p in zip(x, papers, strict=True)
            ),
            "same_direction": sum(
                bool(np.sign(p["advance_min"]) == np.sign(v["advance_min"]))
                for v, p in zip(x, papers, strict=True)
            ),
        }
    return {"n": len(papers), "models": cases}


def run(profiles, raw):
    source = current.run(profiles, raw)
    ref = json.loads(
        (current.BASE.parent / "ssc216_watercolumn_20261230/current.json").read_bytes()
    )
    if source != ref:
        raise ValueError("Current selection mismatch")
    records = {}
    for site, months in source["sites"].items():
        for m, meta in months.items():
            if not meta["eligible"]:
                continue
            pair = -np.load(bearing.ST / (site + m + ".npy"))
            both = pair[:1344].mean(axis=1)
            rms = np.sqrt(np.nanmean(both**2))
            h = meta["thickness_m"]
            row = records[site + "_" + m] = {"height_m": h, "rms_m_s": rms}
            for name, part in (("first", pair[:1344]), ("second", pair[1344:])):
                values = harmonics(part)
                row[name] = {
                    str(mins): scores(v[0], np.mean(v), mins, h, rms)
                    for mins, v in zip(PERIODS, values, strict=True)
                }
    summary = {
        str(m): {
            tag: summarize([row[tag][str(m)] for row in records.values()])
            for tag in ("first", "second")
        }
        for m in PERIODS
    }
    primary = summary["745"]
    guards = {}
    for name in VISC:
        count = primary["second"]["n"]
        record = primary["second"]["models"][name]
        lower_error = all(
            v["models"][name]["mean_error_m_s"] < v["models"][control]["mean_error_m_s"]
            for v in primary.values()
            for control in ("plug", "none")
        )
        guards[name] = bool(
            lower_error
            and record["wins_vs_plug"] > count / 2
            and record["same_direction"] > count / 2
        )
    return {"B": VISC, "sensors": records, "summary": summary, "eligible": guards}


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print(data["eligible"])
    for freq, periods in data["summary"].items():
        for half, table in periods.items():
            print(
                freq,
                half,
                table["n"],
                [
                    (
                        n,
                        *[
                            round(v[k], 5)
                            for k in ("mean_error_m_s", "mean_abs_phase_min")
                        ],
                        v["wins_vs_plug"],
                        v["same_direction"],
                    )
                    for n, v in table["models"].items()
                ],
            )
