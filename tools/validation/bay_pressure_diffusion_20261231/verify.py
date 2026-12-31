"""Check the archived heat, vertical profiles and bottom accounting offline."""

import json
import math
import re
import sys
from pathlib import Path

BASE = {"surface", "mixed", "diffusion", "wind", "contact"}
LOCKED = {"locked_surface", "locked_diffusion"}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def near(a, b, tol=1e-9):
    if not math.isclose(a, b, rel_tol=tol, abs_tol=tol):
        raise ValueError(f"{a} differs from {b}")


def digest(k):
    require(re.fullmatch(r"[a-f0-9]{64}", k), "missing digest")


def support(data, heat):
    require(
        data["source"] == heat["source"]
        and data["field"] == "tauc"
        and data["units"] == "m^2 s^-2",
        "bed stress",
    )
    require({"km", "kh", "kz"}.issubset(data["missing"]), "unreviewed diffusivity")
    require(data["range"] == [43308233, 43717289], "stress extent")
    a, b = data["range"]
    for lead, ranges in heat["later_ranges"].items():
        require(
            any(x <= a and y >= b for x, y in ranges) == (int(lead) in (8, 12, 16)), "later support"
        )
    require(data["stress_intervals"] == [4 * (k // 8) for k in range(24)], "future stress use")
    require(set(data["records"]) == {"0", "4", "8", "12"}, "incomplete bed forcing")
    for key, value in data["records"].items():
        require(
            value["lead_hour"] == int(key) + 4
            and value["utc"] == f"2026-12-31T{int(key) + 7:02}:00:00Z",
            "different issue",
        )
        require(
            0 <= value["minimum"] <= value["weighted_mean"] <= value["maximum"], "negative stress"
        )
        digest(value["raw_sha256"])
        digest(value["weighted_sha256"])
    digest(data["mean_square_velocity_sha256"])


def energy(data, profiles, key, rate):
    scale = (
        1.0
        + data["absolute_input"]
        + data["absolute_vertical"]
        + data["absolute_diffusive"]
        + data["gross_return"]
    )
    near(data["signed_input"], rate)
    require(abs(data["signed_input"]) <= data["absolute_input"] + 1.0e-9, "net heat")
    for k in ("vertical", "diffusive"):
        require(abs(data[k]) <= data["absolute_" + k] + 1.0e-8, "paired energy")
    amount = (
        data["horizontal"]
        + data["vertical"]
        + data["external"]
        + data["direct"]
        + data["diffusive"]
        - data["return"]
    )
    require(abs(amount - data["ending"]) < 1.0e-7 * scale, "bottom energy")
    near(data["direct"], 0.25 * rate if key == "mixed" else 0.0)
    require(abs(data["return"]) <= data["gross_return"] + 1.0e-8, "net return")
    require(
        0.0 <= data["uphill"] <= data["beyond_equal"] + 1.0e-8
        and data["beyond_equal"] <= data["gross_return"] + 1.0e-8
        and 0.0 <= data["uphill_increment"] <= data["gross_return"] + 1.0e-8,
        "artificial transport",
    )
    if key in ("surface", "mixed", "locked_surface"):
        near(data["absolute_diffusive"], 0.0)
    if key in LOCKED:
        near(data["bottom_max_change"], 0.0)
        near(profiles[key]["bottom"], profiles["unheated"]["bottom"])
        near(data["ending"], 0.0)
    else:
        near(data["gross_return"], 0.0)
    change = data["bottom_rms_change"]
    require(0.0 <= change <= data["bottom_max_change"] + 1.0e-10, "anomaly")
    require(
        abs(profiles[key]["bottom"] - profiles["unheated"]["bottom"]) <= change + 1.0e-10,
        "profile mismatch",
    )


def report(data, metadata, prior, sun):
    require(
        data["source"] == prior["source"] == metadata["source"]
        and data["shear"] == metadata["mean_square_velocity_sha256"],
        "water identity",
    )
    require(metadata["wind_sha256"] == prior["wind_sha256"], "wind changed")
    require(data["solar"] == sun and data["counts"] == prior["counts"], "different clock")
    labels = BASE if sun else BASE | LOCKED
    methods = labels | {"hold", "unheated"}
    require(len(data["windows"]) == 4, "missing restart")
    for i, w in enumerate(data["windows"]):
        first = prior["windows"][i]
        for k in (
            "hours",
            "start",
            "finish",
            "steps",
            "control_sha256",
            "initial_sha256",
            "target_sha256",
            "mean_target_sha256",
        ):
            require(first[k] == w[k], "changed " + k)
        require(
            0.0 < w["max_fraction"] <= 0.6500000001
            and w["matrix_relative"] < 5.0e-11
            and w["excess"] < 1.0e-9,
            "unstable update",
        )
        require(
            set(w["summary"]) == methods and set(w["ledger"]) == labels | {"salt", "unheated"},
            "variant set",
        )
        for item in w["summary"].values():
            require(item["low"] <= item["high"], "temperature")
            digest(item["sha256"])
        for label, item in w["ledger"].items():
            error = item["initial"] + item["source"] + item["other"] - item["ending"]
            require(
                item["maximum"] < 5.0e-11 and abs(error) / max(item["scale"], 1.0) < 5.0e-11,
                "energy ledger",
            )
            if label in labels:
                near(item["initial"], 0.0)
                near(item["source"], w["ledger"]["surface"]["source"])
                require(item["bottom_relative"] < 1.0e-8, "individual bed accounting")
            else:
                near(item["source"], 0.0)
        masks = set(first["scores"])
        require(
            len(masks) == 23
            and masks == set(w["scores"]) == set(w["profiles"]) == set(w["diagnostics"]),
            "coverage",
        )
        for site in masks:
            scores = w["scores"][site]
            profile = w["profiles"][site]
            table = w["diagnostics"][site]
            require(
                set(scores) == set(profile) == methods and set(table["energy"]) == labels,
                "site support",
            )
            d = table["mixing"]
            require(
                0.0 < d["upper_seconds"] <= w["hours"] * 3600
                and 0.0 < d["lower_seconds"] <= w["hours"] * 3600
                and d["bed_friction"] >= 0.0,
                "contact duration",
            )
            for mode in ("wind", "contact"):
                require(1.0e-5 - 1.0e-12 <= d[mode] <= d["diffusion"] + 1.0e-12, "diffusivity")
            rates = first["exposure"][site]["rates"]
            rate = rates["surface_solar" if sun else "surface"]
            for name in labels:
                energy(table["energy"][name], profile, name, rate)
            for name, test in scores.items():
                rms = test["volume_rms"]
                require(test["area_rms"] >= 0 and rms >= abs(test["volume_bias"]) - 1.0e-10, "RMS")
                if rms > 0:
                    near(test["bias_fraction"], (test["volume_bias"] / rms) ** 2)
                require(profile[name]["profile"] >= rms - 1.0e-10, "lower envelope")
                require(
                    profile[name]["profile"] ** 2 + 1.0e-10
                    >= 0.25 * (profile[name]["top"] ** 2 + profile[name]["bottom"] ** 2),
                    "upper and lower groups",
                )
            for name in ("hold", "unheated", "mixed", "surface"):
                original = name + ("_solar" if sun and name in ("mixed", "surface") else "")
                for metric in ("volume_rms", "volume_bias", "area_rms"):
                    near(scores[name][metric], first["scores"][site][original][metric], 1.0e-10)
                for metric in ("profile", "top", "bottom"):
                    near(profile[name][metric], first["profiles"][site][original][metric], 1.0e-10)


def checks(root, base):
    def load(path):
        v = json.loads(path.read_bytes())
        json.dumps(v, allow_nan=False)
        return v

    prior = load(base.parent / "bay_pressure_penetration_20261231" / "delivery.json")
    heat = load(base.parent / "bay_pressure_heat_20261231" / "surface.json")
    metadata = load(root / "input.json")
    support(metadata, heat)
    original = load(root / "constant.json")
    solar = load(root / "sun.json")
    report(original, metadata, prior, False)
    report(solar, metadata, prior, True)
    for i in (1, 2):
        # No sunlight is present in either night window.
        a = original["windows"][i]
        b = solar["windows"][i]
        for k in BASE:
            require(a["summary"][k] == b["summary"][k], "nighttime forcing")
    print("Checked bed forcing, 23 masks, both source budgets, four windows and bottom ledgers.")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    checks(Path(sys.argv[1]) if len(sys.argv) > 1 else base, base)
