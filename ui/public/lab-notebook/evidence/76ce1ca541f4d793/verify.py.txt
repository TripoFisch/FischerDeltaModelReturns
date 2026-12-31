"""Verify archived heat identity, causal lag and water controls with standard Python."""

import datetime as dt
import json
import math
import re
import sys
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def near(a, b, tol=1e-10):
    require(math.isclose(a, b, rel_tol=tol, abs_tol=tol), f"{a} differs from {b}")


def archive(info):
    require(
        info["source"] == "6a40bac35ac68ae40c54b6f21bc18f9d3eb2b8d73be1fbc6dda82e0fea4edcc9",
        "wrong archive",
    )
    require(abs(info["numeric_clock_difference_s"]) < 1e-6, "clock precision")
    require(info["text_time"] == "2026-12-31T07:00:00.000000", "different forecast")
    require(
        info["start"] == int(dt.datetime(2026, 12, 31, 7, tzinfo=dt.UTC).timestamp()), "UTC time"
    )
    require(info["capacity"] == 4186000.0, "changed capacity")
    require(
        set(info["fields"])
        == {"short_wave", "long_wave", "net_heat_flux", "latent_heat_flux", "sensible_heat_flux"},
        "different forcing",
    )
    require(info["fields"]["short_wave"]["area_rms"] == 0.0, "double counting sunlight")
    require(info["components"]["dry_1_sun_0"]["area_rms"] < 1.0e-4, "component mismatch")
    require(set(info["later_ranges"]) == {str(i) for i in range(5, 18)}, "missing range")
    for ranges in info["later_ranges"].values():
        for offset, end in ranges:
            for left, right in info["chunks"].values():
                require(end <= left or offset >= right, "later forecast support requires review")
    for item in info["regions"].values():
        values = item["sunlight"]
        require(len(values) == 25 and min(values) >= 0 and max(values) > 0, "solar support")
        require(max(values[:17]) == 0, "unexpected night heating")


def ledger(values, key):
    expected = {"salinity", "temperature"}
    channels = ["surface"] if key == "1" else ["surface", "mixed"]
    expected.update(
        f"{path}_{label}" for path in channels for label in ("unit", "archive", "solar")
    )
    require(set(values) == expected, "incomplete source budgets")
    for label, s in values.items():
        require(s["max_relative"] < 5e-12, "heat response imbalance")
        q = s["final"] - s["initial"] - s["source"] - s["external"]
        require(abs(q) / max(s["scale"], 1.0) < 5e-12, "missing heat or water")
        if label in ("salinity", "temperature"):
            require(s["source"] == 0.0, "altered base")
        else:
            require(s["initial"] == 0.0, "unexpected correction")
            if "solar" in label or "unit" in label:
                require(s["source"] >= 0.0, "negative forcing")
            if "mixed" in label:
                near(values[label.replace("mixed", "surface")]["source"], s["source"])


def methods(key, index):
    paths = ["surface"] if key == "1" else ["surface", "mixed"]
    labels = ["signed", "inverted", "solar", "signed_solar", "inverted_solar"]
    if index > 1:
        labels += ["bay", "pablo", "east", "bay_solar", "pablo_solar", "east_solar"]
    return {"hold", "unheated", *(f"{path}_{item}" for path in paths for item in labels)}


def same(v, w):
    for feature in ("volume_rms", "volume_bias", "area_rms"):
        near(v[feature], w[feature])


def verify(data, info, prior):
    json.dumps([data, info], allow_nan=False)
    archive(info)
    require(
        data["source"] == info["source"] and data["counts"] == prior["counts"],
        "different forecast transfer",
    )
    require(len(data["footprints"]) == 23 and data["footprints"]["bay_all"] == 6916, "coverage")
    require(set(data["windows"]) == {"1", "4"}, "missing layer trial")
    for key, series in data["windows"].items():
        require(len(series) == 4, "missing window")
        controls = prior["trials"][key]["windows"]
        for i, w in enumerate(series):
            previous = controls[i]
            for field in ("start", "finish", "hours", "initial_sha256", "mean_target_sha256"):
                require(w[field] == previous[field], "changed time or concentration")
            require(
                w["control_sha256"] == previous["ledger"]["net"]["final_sha256"],
                "unheated forecast changed",
            )
            require(
                w["steps"] == previous["ledger"]["net"]["steps"] and w["maximum"] <= 0.6500000001,
                "clock",
            )
            require(w["prior"] == ({} if i <= 1 else series[i - 1]["next_period"]), "leakage")
            if i in (0, 3):
                require(not w["next_period"], "unexpected training")
            else:
                paths = {"surface"} if key == "1" else {"surface", "mixed"}
                require(set(w["next_period"]) == paths, "missing deposition")
                for estimates in w["next_period"].values():
                    for zone, label in (
                        ("bay", "bay_all_inside"),
                        ("pablo", "san_pablo_inside"),
                        ("east", "transfer_inside"),
                    ):
                        v = estimates[zone]
                        require(
                            v["end"] == int(dt.datetime.fromisoformat(w["finish"]).timestamp()),
                            "late estimate",
                        )
                        require(v["count"] == data["footprints"][label], "donor support")
                        near(v["total"], v["other"])
            ledger(w["ledger"], key)
            labels = methods(key, i)
            require(set(w["summary"]) == labels, "omitted method")
            for record in w["summary"].values():
                require(
                    re.fullmatch("[0-9a-f]{64}", record["sha256"])
                    and record["minimum"] <= record["maximum"],
                    "trajectory",
                )
            require(set(w["scores"]) == set(data["footprints"]), "missing area")
            for site, tests in w["scores"].items():
                require(set(tests) == labels, "missing score")
                for label, score in tests.items():
                    rms = score["volume_rms"]
                    require(
                        score["area_rms"] >= 0 and rms >= abs(score["volume_bias"]) - 1e-10, "RMS"
                    )
                    if rms:
                        near(score["bias_fraction"], (score["volume_bias"] / rms) ** 2)
                    require(
                        min(score["improved"], score["worse"]) >= 0
                        and score["improved"] + score["worse"] <= data["footprints"][site],
                        "cell counts",
                    )
                for label, base in (("hold", "hold"), ("unheated", "net")):
                    same(tests[label], previous["scores"][site]["temperature"][base])
                if i in (1, 2):
                    # No solar flux before the local morning on this issue.
                    for path in ("surface",) if key == "1" else ("surface", "mixed"):
                        same(tests[path + "_solar"], tests["unheated"])
                        same(tests[path + "_signed_solar"], tests[path + "_signed"])
                        same(tests[path + "_inverted_solar"], tests[path + "_inverted"])
    print("Verified thermal response, prior intervals, all controls and 23 masks.")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else here
    verify(
        json.loads((directory / "forcing.json").read_bytes()),
        json.loads((directory / "surface.json").read_bytes()),
        json.loads((here.parent / "bay_pressure_march_20261231" / "common.json").read_bytes()),
    )
