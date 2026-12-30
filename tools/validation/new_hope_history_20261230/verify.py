"""Offline replay, independent unit checks and a positive geometry control."""

import json, sys, subprocess, math
from pyproj import Geod
from rates import HERE, digest


def check(args):
    for script, params, product in (
        ("rates.py", args[3:], "rates.json"),
        ("spacing.py", args, "spacing.json"),
        ("boundary.py", [args[0], args[3]], "stage.json"),
    ):
        target = HERE / product
        assert target.exists()
        before = digest(target)
        subprocess.run(
            [sys.executable, str(HERE / script), *params],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        assert digest(target) == before
    # Test that four points of matching shape and physical size DO pass.
    # Import only in a CLI that has the same cache order as spacing.py.
    from spacing import compare

    pixels = [(0, 0), (100, 17), (60, 150), (290, 85)]
    geod = Geod(ellps="WGS84")

    def move(x, y):
        return geod.fwd(
            -120, 38, math.degrees(math.atan2(x, y)), math.hypot(x, y) * 1828.8 / 74
        )[:2]

    trial = compare(pixels, [move(*p) for p in reversed(pixels)])
    assert trial["4"]["minimum_maximum_gap_m"] < 0.01
    assert (
        trial["4"]["relaxed_compatible"] > 0
        and trial["4"]["arbitrary_shared_scale_compatible"] > 0
    )
    spacing = json.loads((HERE / "spacing.json").read_bytes())
    # Check the three- and four-point exclusions separately from assignments.
    assert (
        spacing["3"]["arbitrary_shared_scale_compatible"]
        == spacing["4"]["arbitrary_shared_scale_compatible"]
        == 0
    )
    assert spacing["3"]["relaxed_minimum_maximum_gap_m"] > 1300
    assert spacing["4"]["relaxed_minimum_maximum_gap_m"] > 3500
    rate = json.loads((HERE / "rates.json").read_bytes())
    j = rate["jones"]["equivalent_pumped"]["159"]
    assert math.isclose(j["cfs"], 140000 * 43560 / (159 * 86400))
    assert math.isclose(j["mm_day"], 140000 / 12000 * 304.8 / 159)
    # Independent manual check of the two end windows against USGS Table 1.
    weeks = rate["twitchell"]["weekly_28_days"]
    for w, af in zip(
        [weeks[0], weeks[-1]],
        [340.79 + 534.75 + 425.17 + 557.10, 207.33 + 177.97 + 168.76 + 163.99],
    ):
        assert math.isclose(w["mm_day"], af / 3636 * 304.8 / 28)
    area_min = min(
        min(s["same_volume_mm_per_day_if_whole_district"].values())
        for rows in rate["hope"].values()
        for s in rows
    )
    assert max(w["meter_sensitivity_mm_day"][-1] for w in weeks) < area_min
    stages = json.loads((HERE / "stage.json").read_bytes())
    assert all(
        s["begin"] and s["begin"][:4] > "1986" for s in stages["usgs"]["stream_series"]
    )
    base = stages["ben"]["windows"]["0"]
    assert base["hours"] == 678 and base["expected_hours"] == 768
    for result in stages["ben"]["windows"].values():
        assert result["hours"] <= result["expected_hours"]
        for offset, v in result["strictly_lower_at_fixed_levels"]["final"].items():
            assert max(v) == 0
    assert math.isclose(
        stages["ben"]["windows"]["1986-04-22"]["ben_min_m"], (3.9 - 0.75) * 0.3048
    )
    return {
        "positive_control_gap_m": trial["4"]["minimum_maximum_gap_m"],
        "replay_products": {
            k: digest(HERE / k) for k in ("rates.json", "stage.json", "spacing.json")
        },
        "sources": {
            p.name: digest(p)
            for p in sorted(HERE.iterdir())
            if p.suffix == ".py" or p.name == "sources.json"
        },
        "passed": [
            "cached_replay",
            "positive_permuted_geometry",
            "contact_exclusion",
            "meter_periods",
            "unit_balance",
            "stage_support",
            "gauge_sensitivity",
        ],
    }


if __name__ == "__main__":
    if len(sys.argv) != 5 or not __debug__:
        raise SystemExit("Supply four caches with assertions enabled")
    result = check(sys.argv[1:])
    out = HERE / "verified.json"
    formatted = (
        json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n"
    ).encode()
    if out.exists():
        assert formatted == out.read_bytes()
    else:
        with out.open("xb") as stream:
            stream.write(formatted)
    print(result["passed"], result["positive_control_gap_m"])
