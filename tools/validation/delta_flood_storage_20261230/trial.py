"""Rebuild New Hope controls. Fit two earlier images and issue the next full view."""

import json
import sys
from pathlib import Path

import numpy as np
from layer import Layer, tests

if not __debug__:
    raise SystemExit("Run with assertions enabled")

CACHE = Path(sys.argv[1])
assert (CACHE / "catalog.json").is_file()
DIR = Path(__file__).resolve().parent
sys.path[:0] = [
    str(DIR.parent / v)
    for v in ("delta_flood_front_20261230", "new_hope_outlet_20261230")
]

from address import digest
from fields import HERE, PAIRS, geometry, inputs, loss_rates, read
from forward import fit
from frame import inside, pixel_area, tile, z


def observations():
    for name, expected in read(HERE / "verified.json")["sha256"].items():
        assert digest(HERE / name) == expected
    info, rows, times = inputs()
    assert info == read(HERE / "fields.json")
    _, beds, _ = geometry()
    original = read(HERE / "scores.json")
    out = []
    for i, target in enumerate(["majority", "core"]):
        b = beds[i]
        for earlier, issue in PAIRS:
            reference = original[target][issue]
            day = reference["next_full"]
            assert day in ["1986-04-06", "1986-04-22", "1986-05-08"]
            elapsed = (times[issue] - times[earlier]).total_seconds()
            lead = (times[day] - times[issue]).total_seconds()
            assert 0 < elapsed and 0 < lead
            for ref in reference["folds"]:
                phase = ref["phase"]
                take = tile != phase
                a, v = (rows[d][i] for d in (earlier, issue))
                h0, h1, n = fit(b, a, v, phase)
                assert (h0, h1, n) == fit(
                    b, np.where(take, -1, a), np.where(take, -1, v), phase
                )
                assert (
                    h1 == ref["inputs"]["issue_m"] and h0 == ref["inputs"]["earlier_m"]
                )
                y = rows[day][i]
                use = take & (y >= 0)
                obs = {
                    "definition": target,
                    "earlier": earlier,
                    "issue": issue,
                    "test": day,
                    "training_phase": phase,
                    "training_cells": n,
                    "h0": h0,
                    "h1": h1,
                    "elapsed": elapsed,
                    "lead": lead,
                    "test_cells": int(use.sum()),
                    "test_wet": int(y[use].sum()),
                    "control_errors": {
                        rule: ref["methods"][method]["scores"][day]["error"]
                        for rule, method in [
                            ("fixed", "jones"),
                            ("estimated", "volume"),
                        ]
                    },
                }
                out.append((obs, b[use], y[use].astype(bool)))
    assert len(out) == 12
    return out


def predict(model, obs, fraction, days, hours, fixed):
    # Hydraulic inputs deliberately restricted to the earlier two images.
    h0, h1, elapsed, lead = [obs[k] for k in ("h0", "h1", "elapsed", "lead")]
    tau = days * 86400
    step = hours * 3600
    v0, v1, u0, u1 = model.train(h0, h1, elapsed, tau, step)
    q_surface = (v0 - v1) / elapsed
    q_soil = (u0 - u1) * fraction / elapsed
    q = q_surface + q_soil if fixed is None else fixed
    result = model.draw(v1, fraction * u1, fraction, tau, q, lead, step)
    assert result["head_m"] <= h1 + 1e-9
    result.update(
        earlier_surface_m3s=q_surface,
        earlier_soil_m3s=q_soil,
        withdrawal_m3s=max(q, 0.0),
        initial_soil_m3=fraction * u1,
        initial_surface_m3=v1,
    )
    return result


def run():
    rows = observations()
    physical = z[inside].astype(float)
    cases = {}
    checks = {
        "synthetic": tests(),
        "prior": digest(HERE / "verified.json"),
        "columns": len(physical),
    }
    layers = {d: Layer(physical, pixel_area, d) for d in [0.25, 1, 2]}
    checks["column_max_m3"] = max(
        layer.verify(physical, pixel_area) for layer in layers.values()
    )
    checks["max_residual_m3"] = 0.0
    checks["solves"] = 0
    for rule, fixed in [("fixed", loss_rates()["jones"][1]), ("estimated", None)]:
        for depth, layer in layers.items():
            for fraction in (0.0, 0.05, 0.15, 0.30):
                if not fraction and depth != 1:
                    continue
                for days in [0, 1, 7, 28] if fraction else [0]:
                    for hours in [3, 0.75] if days else [3]:
                        key = f"{rule}_{depth}_{fraction}_{days}_{hours}"
                        entries = []
                        for obs, ground, wet in rows:
                            r = predict(layer, obs, fraction, days, hours, fixed)
                            pred = ground < r["head_m"]
                            misses = int(np.count_nonzero(wet != pred))
                            if not fraction:
                                assert misses == obs["control_errors"][rule]
                            r["wrong"] = misses
                            r["false_wet"] = int((pred & ~wet).sum())
                            r["false_dry"] = int((~pred & wet).sum())
                            assert r["false_wet"] + r["false_dry"] == misses
                            entries.append(r)
                            checks["solves"] += 1
                            checks["max_residual_m3"] = max(
                                checks["max_residual_m3"], r["balance_error_m3"]
                            )
                        cases[key] = {
                            "rule": rule,
                            "m": depth,
                            "fraction": fraction,
                            "days": days,
                            "hours": hours,
                            "records": entries,
                        }
    return {"checks": checks, "support": [o for o, _, _ in rows], "cases": cases}


def summarize(data):
    out = {}
    cases = data["cases"]
    for key, case in cases.items():
        rule = case["rule"]
        outputs = case["records"]
        baseline = cases[f"{rule}_1_0.0_0_3"]["records"]
        instant = cases[f"{rule}_{case['m']}_{case['fraction']}_0_3"]["records"]

        def clear(control, outcomes=outputs):
            return all(
                r["wrong"] < c["wrong"]
                if s["test"] < "1986-05"
                else r["wrong"] <= c["wrong"]
                for r, c, s in zip(outcomes, control, data["support"], strict=True)
            )

        out[key] = {
            "paired_errors": [
                outputs[k]["wrong"] + outputs[k + 1]["wrong"] for k in range(0, 12, 2)
            ],
            "beats_surface": clear(baseline),
            "beats_equilibrium": clear(instant),
            "limited_steps": sum(x["return_limited_steps"] for x in outputs),
            "strict_pass": clear(baseline) and (case["days"] == 0 or clear(instant)),
        }
    return out


def write(path, obj):
    text = (
        json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    )
    with path.open("x") as stream:
        stream.write(text)


if __name__ == "__main__":
    target = Path(sys.argv[2])
    trial = run()
    stats = summarize(trial)
    write(target / "hydrology.json", trial)
    write(target / "paired.json", stats)
    print(trial["checks"])
    for k, v in stats.items():
        if (
            v["strict_pass"]
            or k.endswith("_3")
            and k.split("_")[1:3] in [["1", "0.0"], ["1", "0.15"], ["2", "0.3"]]
        ):
            print(k, v["paired_errors"], v["strict_pass"], v["limited_steps"])
