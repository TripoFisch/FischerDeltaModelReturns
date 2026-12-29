"""A smooth river and tide prelude, with and without measured channel changes."""

from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from bed import evaluate, network, profile
from corridor import BANK, channel_grid, forcing, propagate, score_group
from river import SITES
from support_strait import dump

PARENTS = ("extended", "length", "lengthBay", "both")
SEQUENCE = {
    "flat": ("strait", ()),
    "flatMap": ("both", ()),
    "turn": ("strait", (2, 3)),
    "turnMap": ("both", (2, 3)),
    "turnWest": ("west", (2,)),
    "turnEast": ("east", (3,)),
}
SCHEDULE = {
    mode + str(hours): (mode, hours, False) for mode in PARENTS for hours in (24, 48)
}
SCHEDULE.update({mode + "Deep": (mode, 0, True) for mode in PARENTS})
SCHEDULE.update(
    {mode: (mode, 24, False) for mode in ("strait", "west", "east", *SEQUENCE)}
)


def single(k, i):
    # Equal intervals. The odd indices are on the seven survey midpoints.
    if i in (0, 14):
        sites = (0,) if i == 0 else (6,)
    elif i % 2:
        sites = (i // 2,)
    else:
        sites = (i // 2 - 1, i // 2)
    z, base, _area, _held = profile(k, sites)
    _, _, _, _, low, high, top, _ = BANK[k]
    surf = np.interp(0, [-0.4, 1.2], [0.5 * (low + high), high])
    width = np.r_[base, np.array([high, top]) - surf + base[-1]]
    levels = np.r_[z, 1.2, 5.0]
    edge = width + np.interp(
        levels, [levels[0], -1.6, -0.4, 1.2, 5.0], [0, 8, 14, 20, 28]
    )
    return levels.tolist(), width.tolist(), edge.tolist()


@lru_cache
def custom(mode, deeper=False):
    key, changes = SEQUENCE.get(mode, (mode, ()))
    nodes, channels = channel_grid("extended") if key == "extended" else network(key)[0]
    rows = list(channels)
    if deeper:
        for j, k in enumerate((1, 4, 5)):
            a, b, length, n, sections = rows[k]
            _, _, _, bed, low, high, top, _ = BANK[k]
            heights = np.array([bed, -1.6, -0.4, 1.2, 5.0])
            old = np.array([0.0, low, 0.5 * (low + high), high, top])
            z = np.insert(heights, 1, -4.0)
            width = np.interp(z, heights, old)
            per = np.interp(z, heights, old + [0, 8, 14, 20, 28])
            excess = np.maximum(0, width - width[1])
            main = (z.tolist(), (width - excess).tolist(), (per - excess).tolist())
            bank = (z[1:].tolist(), excess[1:].tolist(), excess[1:].tolist())
            rows[k] = (a, b, length, n, [main] * len(sections))
            rows[j + 8] = (a, b, length, n, [bank] * len(sections))
    if mode in SEQUENCE:
        for k in (2, 3):
            a, b, length, n, sections = rows[k]
            fill = (
                [single(k, i) for i in range(15)]
                if k in changes
                else [sections[0]] * 15
            )
            rows[k] = (a, b, length, n, fill)
    return nodes, rows


def ramp(raw, extra):
    # The supplied raw signal always starts 48 hours before the original warm-up.
    z = raw[(48 - extra) * 8 :].copy()
    w = np.ones(len(z))
    if extra:
        idx = extra * 8
        w[:idx] = 0.5 * (1 - np.cos(np.pi * np.arange(idx) / idx))
    return z * w, w


def run(probe=False):
    packets = json.loads(Path("dwr-fixed.json").read_bytes())
    info = {}
    pred = {}
    issue_order = ["20230929", *[k for k in packets if k != "20230929"]]
    for day in issue_order:
        qs, qj = [packets[day][k]["mean_m3_s"] for k in SITES]
        hours = 48 if day.startswith("202412") else 336
        raw = forcing(day, hours, 144)[1]
        info[day] = {}
        pred[day] = {}
        for tag, (mode, extra, deeper) in SCHEDULE.items():
            grid = custom(mode, deeper)
            wave, weights = ramp(raw, extra)
            for step in (900, 450):
                key = f"{tag}_56_{step}"
                try:
                    stride = step // 450
                    q, status = propagate(
                        wave[::stride],
                        qs,
                        qj,
                        mode,
                        step,
                        grid,
                        96 + extra,
                        weights[stride::stride],
                    )
                    assert len(q) == hours
                    pred[day][key] = q
                    info[day][key] = status
                except (RuntimeError, ValueError) as e:
                    if probe:
                        print(key, str(e), flush=True)
                    info[day][key] = {"failed": str(e)}
        print(day, len(pred[day]), flush=True)
        if probe:
            return
    dump("sequence-audit", info)
    for label in ("2023", "2024", "archive"):
        original = np.load("dwr-fixed-" + label + ".npz")
        rows = {}
        deltas = {}
        for j, s in enumerate(original["issues"]):
            day = str(s)
            rows[day] = pred[day].copy()
            deltas[day] = {}
            for mode in PARENTS:
                for step in (900, 450):
                    a, b = [f"{mode}{h}_56_{step}" for h in (24, 48)]
                    if a in pred[day] and b in pred[day]:
                        diff = pred[day][a] - pred[day][b]
                        deltas[day][a] = {
                            "rms_m": float(np.sqrt(np.mean(diff**2))),
                            "max_m": float(np.abs(diff).max()),
                        }
            for step in (900, 450):
                key = f"extended_56_{step}"
                rows[day][key] = original[key][j]
        report = score_group(label, rows, "sequence", standard=False)
        report["ramp_differences"] = deltas
        if label != "archive":
            tests = {}
            for base, group in [
                ("extended24", [name for name in SCHEDULE if name.endswith("24")]),
                ("extended48", [name for name in SCHEDULE if name.endswith("48")]),
                ("extendedDeep", [name for name in SCHEDULE if name.endswith("Deep")]),
                ("flat", ["turn"]),
                ("flatMap", ["turnMap"]),
                ("west", ["turnWest"]),
                ("east", ["turnEast"]),
                ("strait", ["flat"]),
                ("both24", ["flatMap"]),
            ]:
                tests.update(evaluate(report, group, (base,), limit=False))
            report["comparisons"] = tests
        dump("sequence-" + label, report)


if __name__ == "__main__":
    run("probe" in sys.argv)
