"""Unfitted Delft section estimates and a physical/prototype transfer test."""

import json
from pathlib import Path

import numpy as np

# Delft Hydraulics Z88, July 1989, Table 8.5. Rows Roompot, Schaar, Hammen.
# Columns ebb (interior to sea), flood (sea to interior). No other construction phase.
DIRECTIONS = ("ebb", "flood")
CHANNELS = ("Roompot", "Schaar", "Hammen")
PHYSICAL = np.array([[1.0, 1.0], [0.98, 1.02], [1.02, 0.99]])
FIELD_LO = np.array([[1.05, 0.99], [1.01, 0.97], [1.01, 0.96]])
FIELD_HI = np.array([[1.05, 0.99], [1.01, 0.97], [1.04, 0.99]])
CAMPAIGNS = ("1986-09-21", "1986-05-26", "1986-05-21")

# Effective geometry before water-level excursions, not the gross embankment.
BAYS = np.array([31, 16, 15])
CLEAR_WIDTH_M = 39.5
W = BAYS * CLEAR_WIDTH_M
A0 = 17600.0
# Cross-sections including piers give a proxy for relative shares, never the net area.
GROSS = np.array([11991.0, 4139.0, 4268.0])
SHARE = GROSS / GROSS.sum()
BEAM_NAP_M = 1.0


def describe():
    return {
        k: {
            "width_m": W[i],
            "approximate_sill_m": -SHARE[i] * A0 / W[i],
            "openings": int(BAYS[i]),
            "gross_area_for_shares": GROSS[i],
            "net_area_proxy": SHARE[i] * A0,
        }
        for i, k in enumerate(CHANNELS)
    }


def field():
    center = 0.5 * (FIELD_LO + FIELD_HI)
    res = {"data": [], "geometry": describe(), "controls": {}}
    for i, channel in enumerate(CHANNELS):
        for j, d in enumerate(DIRECTIONS):
            res["data"].append(
                {
                    "channel": channel,
                    "direction": d,
                    "campaign": CAMPAIGNS[i],
                    "physical": float(PHYSICAL[i, j]),
                    "field_interval": [FIELD_LO[i, j], FIELD_HI[i, j]],
                }
            )
    for name, value in {
        "unit": 1.0,
        "existing": 0.82,
        "gap": PHYSICAL,
        "pooled": PHYSICAL.mean(),
    }.items():
        val = np.broadcast_to(value, center.shape)
        err = val - center
        distance = abs(val - np.clip(val, FIELD_LO, FIELD_HI))
        stat = {
            "values": val.tolist(),
            "signed_error_matrix": err.tolist(),
            "outside_interval_matrix": distance.tolist(),
        }
        for sub, idx in {"all": slice(None), "ebb": 0, "flood": 1}.items():
            e = err[:, idx]
            stat[sub] = {
                "count": e.size,
                "bias": e.mean(),
                "mae": abs(e).mean(),
                "rmse": np.sqrt((e**2).mean()),
                "mean_outside": distance[:, idx].mean(),
                "inside": int((distance[:, idx] == 0).sum()),
                "within_10pct": int((abs(e) <= 0.10 * center[:, idx] + 1.0e-12).sum()),
                "within_15pct": int((abs(e) <= 0.15 * center[:, idx] + 1.0e-12).sum()),
            }
        res["controls"][name] = stat
    return res


if __name__ == "__main__":
    obj = field()
    Path("completion.json").write_text(
        json.dumps(obj, indent=2, allow_nan=False) + "\n"
    )
    print(
        "Average absolute coefficient difference",
        {k: v["all"]["mae"] for k, v in obj["controls"].items()},
    )
