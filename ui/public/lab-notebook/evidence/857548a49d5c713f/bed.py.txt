"""Physically distinct section, length and conveyance tests. No parameter search."""

from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from corridor import BANK, forcing, gates, propagate, score_group
from river import SITES
from support_strait import dump

MAIN = (0, 1, 2, 3, 4, 5)
PASSAGE = (2, 3)
SURVEY = (1, 2, 3, 4, 5)
MODES = {
    "strait": (PASSAGE, (), 1.6),
    "west": ((2,), (), 1.6),
    "east": ((3,), (), 1.6),
    "local": (PASSAGE, PASSAGE, 1.6),
    "length": ((), MAIN, 1.6),
    "lengthBay": ((), (1,), 1.6),
    "lengthPass": ((), PASSAGE, 1.6),
    "both": (PASSAGE, MAIN, 1.6),
    "measured": (SURVEY, (), 1.6),
    "single": (SURVEY, (), None),
    "banks": (SURVEY, (), 4.0),
    "complete": (SURVEY, MAIN, 1.6),
}


@lru_cache
def profile(k, sites=tuple(range(7))):
    src = np.load("transects.npz")
    samples = [src[f"profile_{k}_{j}"] for j in sites]
    assert not any(v[0, 2] or v[-1, 2] for v in samples)
    all_beds = np.sort(np.concatenate([v[v[:, 2] > 0, 0] for v in samples]))
    assert len(all_beds) > 0 and np.all(all_beds < 0) and np.isfinite(all_beds).all()
    dz = 0.01
    levels = np.unique(
        np.r_[
            all_beds[0] - dz,
            np.quantile(all_beds, (np.arange(100) + 0.5) / 100),
            -4.0,
            -1.6,
            -0.4,
            0.0,
        ]
    )
    assert levels[0] < -4 and levels[-1] == 0
    # At discrete steps take half of the sampled bottom plateau. This is the
    # mid-rank CDF, which preserves the volume of a repeated horizontal bed.
    left = np.searchsorted(all_beds, levels, side="left")
    right = np.searchsorted(all_beds, levels, side="right")
    widths = (left + right) * 0.5 * 10 / len(sites)
    mean_area = -all_beds.sum() * 10 / len(sites)
    held_area = np.trapezoid(widths, levels)
    assert abs(held_area / mean_area - 1) < 0.01
    assert abs(widths[-1] - len(all_beds) * 10 / len(sites)) < 1e-7
    return levels, widths, mean_area, held_area


@lru_cache
def network(mode):
    measured, distances, divider = MODES[mode]
    sections = json.loads(Path("sections.json").read_bytes())["profiles"]
    rows = []
    extra = []
    specs = []
    for k, (a, b, length, bed, low, high, top, n) in enumerate(BANK):
        if k in distances:
            length = sections[str(k)]["length"]
        z = np.array([bed, -1.6, -0.4, 1.2, 5.0])
        w = np.array([0.0, low, 0.5 * (low + high), high, top])
        p = w + [0.0, 8.0, 14.0, 20.0, 28.0]
        source = None
        if k in measured:
            base, section, area, held = profile(k)
            top_width = w[-2:] - np.interp(0, z, w) + section[-1]
            z = np.r_[base, z[-2:]]
            w = np.r_[section, top_width]
            offsets = np.interp(z, [z[0], -1.6, -0.4, 1.2, 5.0], [0, 8, 14, 20, 28])
            p = w + offsets
            source = {"area": area, "calculated": held}
        surplus = np.zeros_like(w)
        if divider is not None and k in (1, 4, 5):
            (j,) = np.flatnonzero(np.isclose(z, -divider, atol=1e-10, rtol=0))
            surplus = np.maximum(w - w[j], 0)
            side = (z[j:].tolist(), surplus[j:].tolist(), surplus[j:].tolist())
            extra.append((a, b, float(length), n, [side] * 5))
        body = (z.tolist(), (w - surplus).tolist(), (p - surplus).tolist())
        np.testing.assert_allclose(np.asarray(body[1]) + surplus, w)
        np.testing.assert_allclose(np.asarray(body[2]) + surplus, p)
        assert np.all(np.diff(z) > 0) and np.all(np.diff(w) >= 0)
        rows.append((a, b, float(length), n, [body] * 5))
        specs.append(
            {
                "number": k + 1,
                "length": float(length),
                "heights": z.tolist(),
                "width": w.tolist(),
                "perimeter": p.tolist(),
                "side": surplus.tolist(),
                "survey": source,
            }
        )
    return (9, rows + extra), specs


def evaluate(summary, modes=MODES, references=("extended", "strait"), limit=True):
    tests = {}
    for key in references:
        for mode in modes:
            if key == mode:
                continue
            if (
                limit
                and key == "strait"
                and mode not in ("measured", "single", "banks", "complete")
            ):
                continue
            for step in (900, 450):
                first = f"{key}_56_{step}"
                second = f"{mode}_56_{step}"
                identity = second + "_against_" + key
                if not all(
                    first in summary[band].get("models", {})
                    and second in summary[band].get("models", {})
                    for band in ("whole", "week2", "day14")
                ):
                    tests[identity] = {"missing": True}
                    continue

                def reduced(row, first=first, second=second):
                    return {
                        "control_56_900": row[first],
                        "extended_56_900": row[second],
                        "local56": row["local56"],
                    }

                test = {
                    band: {
                        "models": reduced(summary[band]["models"]),
                        "days": {
                            d: reduced(q) for d, q in summary[band]["days"].items()
                        },
                    }
                    for band in ("whole", "week2", "day14")
                }
                check = gates(test, ["extended_56_900"])["extended_56_900"]
                check["control"] = first
                tests[identity] = check
    return tests


def run(probe=False):
    packs = json.loads(Path("dwr-fixed.json").read_bytes())
    info = {}
    pred = {}
    for day, inflow in packs.items():
        assert all(inflow[k]["eligible"] for k in SITES)
        qs, qj = [inflow[k]["mean_m3_s"] for k in SITES]
        hours = 48 if day.startswith("202412") else 336
        wave = forcing(day, hours)[1]
        info[day] = {}
        pred[day] = {}
        for mode in MODES:
            grid, _ = network(mode)
            for step in (900, 450):
                key = f"{mode}_56_{step}"
                try:
                    q, status = propagate(
                        wave[:: step // 450], qs, qj, mode, step, grid
                    )
                    assert len(q) == hours
                    pred[day][key] = q
                    info[day][key] = status
                except (RuntimeError, ValueError) as e:
                    if probe:
                        raise
                    info[day][key] = {"failed": str(e)}
        print(day, len(pred[day]), flush=True)
        if probe:
            return
    dump("bed-sections", {key: network(key)[1] for key in MODES})
    dump("bed-audit", info)
    for label in ("2023", "2024", "archive"):
        original = np.load("dwr-fixed-" + label + ".npz")
        rows = {}
        for j, s in enumerate(original["issues"]):
            day = str(s)
            rows[day] = pred[day].copy()
            for mode in ("control", "extended"):
                for step in (900, 450):
                    key = f"{mode}_56_{step}"
                    rows[day][key] = original[key][j]
        report = score_group(label, rows, "bed", standard=False)
        if label != "archive":
            report["comparisons"] = evaluate(report)
        dump("bed-" + label, report)


if __name__ == "__main__":
    run("probe" in sys.argv)
