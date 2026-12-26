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
        assert name.endswith("-direction")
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
        assert len(summary["wave_change_m"]) == 4
        assert all(0 <= x <= 90 for x in waves["spreadDegrees"])
        summary["bulk_fallback"] = waves["fallback"]
    from math import isfinite

    from verdict import verify

    prior = gates.HERE.parent / "twelfth/evidence"
    for key, summary in result.items():
        _, event, scale = key.split("_")
        row = read("ocean_" + key)
        assert row == read("ocean_" + key, prior)
        short = event + "_" + scale
        sec = read("section_" + short)
        assert len(sec["z"]) == len(sec["coarse"]) == len(row["storage_m3"]) + 240
        assert all(len(a) == len(sec["x"]) and all(map(isfinite, a)) for a in sec["z"])
        assert all(
            abs(
                max(a[i] for a in sec["coarse"][240:])
                - row["propagation"][5 + i]["level"]
            )
            < 1e-9
            for i in range(4)
        )
        sites = summary["nested"] = {}
        kb = "01407081"
        reference = row["sites"][kb]
        summary["offshore_distance_m"] = row["locations"][0][3]
        pairs = read("paired_" + short)
        assert set(pairs) == ({"6", "8", "12"} if short == "sandy_5" else {"8", "12"})
        for k, pair in pairs.items():
            p = read("shore_" + short + "_" + k)
            d = p["checks"]
            assert (
                d["lost"] == d["limited"] == 0
                and 0 <= d["closure"] < 1e-9
                and 0 < d["peakCourant"] < 1
            )
            assert abs(sum(d["exchange"]) - d["storage"]) < 1
            meta = p["meta"]
            assert (
                meta["xy"][2] < 30 and meta["node_distance"] < 30 and meta["bed"] < -1
            )
            wet = min(p["gate"]) - meta["minimum"]
            assert wet > 0.02
            for kind, m in pair.items():
                assert m["plain"] == reference["plain"]
                w = m["wind"]
                assert (
                    w["n"] == reference["wind"]["n"]
                    and w["observed"] == reference["wind"]["observed"]
                )
                assert m["trace"]["observed"] == pair["gate"]["trace"]["observed"]
                assert len(p[kind]) == len(m["trace"]["model"]) == m["possible"]
                assert (
                    max(
                        abs(a - b)
                        for a, b in zip(p[kind], m["trace"]["model"], strict=True)
                    )
                    < 1e-9
                )
                verify(m["trace"], w)
                if event == "sandy":
                    assert m["trace"]["observed"] == reference["trace"]["observed"]
                    assert w["n"] == 201 and m["possible"] == 421 and not m["passes"]
                    assert (
                        abs(max(p[kind]) - 4.20624 - m["peak_only"]["difference_m"])
                        < 1e-9
                    )
                    assert m["peak_only"]["lag_minutes"] == 6 * (
                        p[kind].index(max(p[kind])) - 189
                    )
                else:
                    rise, lag, fall = w["lag_min"]
                    assert m["passes"] == (
                        abs(w["delta_m"]) <= 0.10
                        and abs(lag) <= 15
                        and max(abs(rise), abs(fall)) <= 30
                        and w["rmse"] < m["plain"]["rmse"]
                    )
            m = pair["gate"]
            w = m["wind"]
            out = sites[k] = {
                "dx": meta["dx"],
                "dy": meta["dy"],
                "distance_m": meta["xy"][2],
                "wet_m": wet,
                "closure": d["closure"],
                "courant": d["peakCourant"],
                "n": w["n"],
                "possible": m["possible"],
                "rmse": w["rmse"],
                "old_rmse": pair["old"]["wind"]["rmse"],
                "peak_m": max(p["gate"]),
                "old_m": max(p["old"]),
                "passed": m["passes"] and w["n"] == m["possible"],
            }
            if event == "sandy":
                out.update(
                    delta_m=m["peak_only"]["difference_m"],
                    lag=m["peak_only"]["lag_minutes"],
                    order_m=max(p["gate"]) - row["propagation"][6]["level"],
                )
                assert not out["passed"]
            else:
                out.update(delta_m=w["delta_m"], lag=w["lag_min"])
    return result
