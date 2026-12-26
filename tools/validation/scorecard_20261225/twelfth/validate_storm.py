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
    previous = gates.HERE.parent / "tenth/evidence"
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
        name, event, scale = key.split("_")
        control = name.split("-advect")[0] + "-advect"
        if name == control:
            assert read("ocean_" + key, previous) == row
            continue
        prior = gates.HERE.parent / "eleventh/evidence"
        if "-waves" in name:
            assert read("ocean_" + key, prior) == row
        waves = checks["waves"]
        assert 0 < waves["maximumRatio"] <= (0.45 if "-early" in name else 0.6) + 1e-9
        assert len(waves["probes"]) == 4 and all(
            len(p) == len(row["storage_m3"]) + 239 and min(p) >= 0
            for p in waves["probes"]
        )
        summary["probe_peak_Hs_m"] = [max(x[240:]) for x in waves["probes"]]
        summary["buoy_gaps"] = waves["gaps"]
        control_key = f"ocean_{control}_{event}_{scale}"
        ref = read(control_key, previous)
        assert ref["ports"] == row["ports"] and ref["locations"] == row["locations"]
        summary["wave_change_m"] = [
            x["level"] - y["level"]
            for x, y in zip(row["propagation"][5:], ref["propagation"][5:], strict=True)
        ]
        if "-half" not in name:
            assert len(summary["wave_change_m"]) == 4
        if "-split" in name:
            stages = checks["iterations"]
            assert len(stages) == 4
            a, b, _, d = stages
            assert a["sea"] == b["sea"]
            summary["hook_fit"] = [s["hook_rmse"] for s in stages]
            assert abs(d["hook_rmse"] - checks["hook_rmse"]) < 1e-10
            for stage in stages:
                assert stage["closure"] < 1e-9
                assert len(stage["levels"]) == len(row["storage_m3"])

            def crest(item):
                return [max(v) for v in zip(*item["levels"], strict=True)]

            summary["matched_m"] = [crest(a), crest(b)]
            for i, j in enumerate([1, 5, 6]):
                assert abs(crest(a)[i] - ref["propagation"][j]["level"]) < 1e-9
                assert abs(crest(d)[i] - row["propagation"][j]["level"]) < 1e-9
        if "-direction" in name:
            assert all(0 <= x <= 90 for x in waves["spreadDegrees"])
            summary["bulk_fallback"] = waves["fallback"]
    return result
