"""Offline verification of the published aggregate evidence. No raw forecast files needed."""

import json
import math
from pathlib import Path


def read(path):
    data = json.loads(path.read_bytes())

    def finite(x):
        if isinstance(x, dict):
            return all(map(finite, x.values()))
        if isinstance(x, list):
            return all(map(finite, x))
        if isinstance(x, float):
            return math.isfinite(x)
        return True

    if not finite(data):
        raise ValueError("nonfinite evidence in " + path.name)
    return data


def check(ok, why):
    if not ok:
        raise ValueError(why)


def review(folder):
    items = (
        "sources",
        "hourly",
        "donor",
        "attribution",
        "shelf",
        "vector",
        "turn",
        "cones",
        "pinch",
        "exact",
        "curl",
        "interval",
        "actual",
        "capacity",
        "remap",
    )
    reports = {name: read(folder / (name + ".json")) for name in items}
    total = 0
    segments = 0
    for name, n, expected in (("first", 43, 147.07378), ("second", 45, 164.89793)):

        def load(k, name=name):
            return reports[k][name]

        source = load("sources")
        check(source["hours"] == 336 and source["native_hours"] == n, "wrong release")
        check(
            source["first"] > source["available"] and source["protected_inside"] == 10550,
            "wrong support",
        )
        check(source["triangles"] == 14899 and source["shared"] == 66, "different topology")
        base = load("hourly")["control"]["all"]
        check(abs(base["net_m3_s"]["rms"] - expected) < 1e-4, "wrong baseline")
        attr = load("attribution")["all"]
        check(
            attr["identity_error"] < 1e-6
            and math.isclose(attr["all"]["rms"], base["net_m3_s"]["rms"]),
            "invalid source attribution",
        )
        check(load("shelf")["area_identity_max_m3_s"] < 1e-5, "water integral disagreement")
        check(
            load("hourly")["protected"]["all"]["physical_hours"] == 3,
            "unconstrained result omitted",
        )
        donor = load("donor")["contact"]["all"]
        check(donor["certified"] == donor["failed"] and donor["failed"] > 0, "missing cut failure")
        check(load("vector")["strict"]["all"]["screens_passed"] < 336, "strict variant lost")
        check(load("turn")["offset"]["all"]["screens_passed"] < 336, "slope violation lost")
        clean = load("interval")
        check(
            clean["routes"]["sufficient"] == load("cones")["all"]["screens_passed"],
            "pressure outcomes differ",
        )
        check(sum(clean["routes"].values()) == 336, "missing route")
        for phase, hours, count in (
            ("all", 336, 335),
            ("native", n, n - 1),
            ("continued", 336 - n, 336 - n),
        ):
            h = clean["active"][phase]
            check(h["hours"] == h["screens_passed"] == h["water_passed"] == hours, "hourly screen")
            check(
                h["forbidden_sum"] == 0 and h["peak_max"] <= 1.01 and h["fast_max"] == 0,
                "lost protection",
            )
            check(
                h["max_flux_residual"] <= 1e-6 and h["max_split_error"] <= 1e-6,
                "inconsistent profile",
            )
            t = clean["intervals"][phase]
            check(t["intervals"] == t["closure"] == t["screen"] == count, "interval screen")
            check(
                max(t[k + "_max"] for k in ("cell", "ocean", "independent", "boundary")) < 1e-6,
                "interface residual",
            )
            check(
                t["gate_max"] == t["stable_max"] == 0 and t["jump_max"] <= 1, "interval protection"
            )
            for side in ("bay", "coast"):
                check(
                    t[side]["pass"] == count
                    and t[side]["jump_max"] <= 1
                    and max(t[side]["slope_max"], t[side]["speed_max"]) <= 2,
                    "unresolved vector",
                )
        actual = load("actual")
        cap = load("capacity")["all"]
        check(
            actual["joint"]["all"]["rejected"] == cap["required_change_intervals"] == 334,
            "closure and independent lower bound do not agree",
        )
        check(
            cap["negative_sum"] > 0 and cap["safe_total"] == actual["joint"]["all"]["solved"] == 1,
            "negative result missing",
        )
        total += clean["hours"]
        segments += clean["intervals"]["all"]["intervals"]
    first = reports["exact"]["first"]
    check(first["at"] == 74 and first["screen"] and first["water"], "unresolved exception")
    check(
        len(reports["pinch"]["first"]["exceptions"]) == 1
        and not reports["curl"]["first"]["both"]["screen"],
        "negative shape trial missing",
    )
    check(reports["remap"]["second"]["intervals"] == 44, "wrong source span")
    print(total, "hourly and", segments, "interval screens verified")
    print(
        "The absolute storage hypothesis still fails on 668 intervals. Forecast skill was not scored."
    )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path, nargs="?", default=Path(__file__).resolve().parent)
    review(p.parse_args().folder)
