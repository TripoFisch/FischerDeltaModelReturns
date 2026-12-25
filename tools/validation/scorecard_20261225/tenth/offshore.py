"""Check ocean experiments on the same masks as the ninth storm review."""

import json
from datetime import datetime
from pathlib import Path

import baymouth
import gates
from gates import read

NINE = gates.HERE.parent / "ninth/evidence"


def assess():
    cases = json.loads(Path(__file__).with_name("experiments.json").read_bytes())[
        "sandy"
    ]

    def reader(key, *args):
        if key == "figure18":
            return read(key, NINE)
        if key.startswith("momentum_"):
            row = read(key.replace("momentum_", "ocean_", 1))
            return row
        return read(key, *args)

    result = baymouth.assess(cases, reader, widened=True)
    table = read("stations")["sites"]
    for key, summary in result.items():
        row = read("ocean_" + key)
        checks = row["checks"]
        summary.update(
            hook_rmse_m=checks["hook_rmse"],
            ports=row["ports"],
            closure=checks["closure"],
        )
        if "audit" in key:
            match = summary["independent"] = {}
            for name, v in checks["independent"].items():
                _, _, kind, y, t = table[name]
                assert kind == "storm tide" and v["distance_m"] <= 1500
                assert y == v["obs_m"] and t == v["obs_utc"]
                lag = (
                    datetime.fromisoformat(v["model_utc"]) - datetime.fromisoformat(t)
                ).total_seconds() / 60
                match[name] = [v["model_m"] - y, lag, v["distance_m"]]
        if "inverse" in key:
            assert checks["uncorrected"]["closure"] < 1e-9
        if key.startswith("fixed-field"):
            ref = read("momentum_" + key.removeprefix("fixed-"), NINE)
            assert row["sites"] == ref["sites"] and checks == ref["checks"]
    return result
