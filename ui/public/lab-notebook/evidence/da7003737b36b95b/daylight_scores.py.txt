"""Check thermal exposures against fixed controls on exactly paired observations."""

import json
import sys
from pathlib import Path

import numpy as np
from daylight import NAMES
from projection import CONTROL, KEYS, SITES, evaluate, factor, load

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "delta_heat_change_20261230"
CONTROLS = (*CONTROL, "residual")
VARIANTS = ("phase", "cumulative", "section")


def factors(r, markers, day_sun):
    depth = r["depth_m"]
    baseline = np.asarray(r["daily_demand_W_m2"]) + r["residual_W_m2"]
    s, u, d, c = [np.asarray(markers[name]) for name in NAMES]
    if not (depth > 0 and np.min(u) > 0 and np.min(c) > 0):
        raise ValueError("Undefined exposure time")
    stationary = np.cumsum(day_sun) / np.arange(1, len(day_sun) + 1)
    delta = {"phase": (s - d) / u, "cumulative": s / u - stationary, "section": depth * (s - d) / c}
    assert np.isclose(factor(baseline), r["weights"]["residual"])
    weights = {k: factor(baseline + v) for k, v in delta.items()}
    return weights, {
        "weights": weights,
        "endpoints": markers,
        "changes": {k: v.tolist() for k, v in delta.items()},
        "channel_hours": float(c[-1] / 3600),
        "effective_hours": float(u[-1] * depth / 3600),
    }


def run(root, archive, out):
    folder = out / "scores"
    folder.mkdir(exist_ok=True)
    prior = load(OLD / "projection.json")
    for d in KEYS:
        rec = prior["issues"][d]["meta"]
        dose = load(out / (d + ".json"))
        for k in ("water", "issue", "cycle", "supported_h"):
            assert dose[k] == rec[k]
        assert rec["driver"] == dose["driver_sha256"]
        assert all(v["relative"] < 1e-7 for v in dose["ledger"].values())
        data = {
            "issue": rec["issue"],
            "water": rec["water"],
            "full_h": rec["full_h"],
            "exposure": dose,
            "effects": {},
        }
        with np.load(root / "heatchange" / "project" / (d + ".npz")) as f, np.load(out / (d + ".npz")) as z:
            assert list(f["sites"]) == list(z["sites"]) == list(SITES)
            np.testing.assert_array_equal(f["times"][:672], z["times"])
            arrays = {name: f[name] for name in (*CONTROLS, "times", "sites")}
            for name in VARIANTS:
                arrays[name] = arrays["base"].copy()
            for j, s in enumerate(SITES):
                if s not in rec["estimates"]:
                    continue
                markers = {k: z[k][95::96, j].tolist() for k in NAMES}
                w, data["effects"][s] = factors(rec["estimates"][s], markers, dose["daily_sun"])
                for k, a in w.items():
                    arrays[k][:, j] = a * arrays["moving"][:, j] + (1.0 - a) * arrays["partition"][:, j]
        np.savez(folder / (d + ".npz"), **arrays)
        (folder / (d + ".json")).write_text(json.dumps(data, allow_nan=False) + "\n")
    evaluate(
        folder, archive, out, "daylight", prior, CONTROLS, VARIANTS, ("average", "coherence", "residual")
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
