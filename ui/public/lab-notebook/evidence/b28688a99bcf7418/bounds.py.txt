"""Bound the pool area by the earlier surveyed volume, allowing for published rounding."""

import json
import sys
from pathlib import Path

from edge import SURVEY, make
from fdmr_plugins import flooded
from fdmr_plugins.dsm2.study import ACRE_M2, US_FT, surveyed_table, table_volume


def bracket(volume, curve):
    """Invert volume below zero only. No need to assume above-zero areas."""
    area = volume / 1.5
    for _ in range(4):
        table = surveyed_table([(0, area / ACRE_M2)], curve)
        units = table_volume(table, 0.0) * ACRE_M2 * US_FT
        area *= volume / units
    if abs(units - volume) > 30:
        raise ValueError("Unexpected rounding of table")
    return area


def assess(inputs):
    source = Path(__file__).resolve().parents[1] / "experiments/results.md"
    if "| Franks Tract | 35.7 | 18.9 |" not in source.read_text():
        raise ValueError("Published result changed")
    survey = flooded.load_surveys(SURVEY.parent)["franks_tract"]
    goals = {
        order + "_" + k: v
        for order in ("cost", "first")
        for k, v in zip(("low", "mid", "high"), (18.85e6, 18.9e6, 18.95e6), strict=True)
    }
    limits = {k: bracket(v, survey) for k, v in goals.items()}
    geo, _ = make(inputs, targets=limits)
    return limits, geo


def serialize(inputs, dest):
    limits, geo = assess(inputs)
    alt = {
        "receipt": geo["receipt"],
        "profiles": {"strict": geo["profiles"]["cost_mid"]},
        "pool_m2": limits["cost_mid"],
    }
    (dest / "survey_edge.json").write_text(
        json.dumps(alt, indent=2, allow_nan=False) + "\n"
    )
    goals = {
        k: {"low": 18.85e6, "mid": 18.9e6, "high": 18.95e6}[k.split("_")[1]]
        for k in limits
    }
    result = {}
    for key, v in geo["audit"].items():
        row = {
            "target_m2": limits[key],
            "target_m3": goals[key],
            "mapped_m2": v["reserved_m2"],
            "mapped_m3": v["measured_m3"],
            "volume_difference": v["measured_m3"] / goals[key] - 1.0,
            "channel_coverage": {n: b["coverage"] for n, b in v["branches"].items()},
            "touches_frame": v["frame"],
        }
        result[key] = row
    return result


if __name__ == "__main__":
    data = serialize(Path(sys.argv[1]), Path(sys.argv[2]))
    (Path(sys.argv[2]) / "bounds.json").write_text(
        json.dumps(data, indent=2, allow_nan=False) + "\n"
    )
    for k, v in data.items():
        print(k, v)
