"""Independent checks of coverage, pressure fits, geometry, mass and transport."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(path):
    f = Path(path)
    assert f.name == path
    b = f.read_bytes()
    if f.suffix in (".py", ".md", ".json", ".sha256"):
        b = b.replace(b"\r\n", b"\n")
    return sha256(b).hexdigest()


def locks():
    manifests = sorted(Path().glob("*.sha256"))
    for file in manifests:
        for line in file.read_text().splitlines():
            h, name = line.split("  ", 1)
            assert digest(name) == h, name
    print(len(manifests), "registered manifests verified")


def gates():
    markers = read("markers")
    assert markers["pdf_sha256"] == read("receipt-survey")["sha256"]
    m = markers["evidence"]
    assert m["raw_symbols"] == m["unambiguous_head_pairs"] == m["low"] + m["high"] == 27
    assert m["equation_error_at_diamond_x_cfs"] < 0.04
    for fit in [read("pipe"), *read("losses")["panels"].values()]:
        for panel in fit["tracks"].values():
            block = panel["matched"]
            for k, item in block["all"].items():
                low, high = block["low"][k], block["high"][k]
                assert item["n"] == low["n"] + high["n"] == 27
                pooled = np.sqrt(
                    (low["rmse"] ** 2 * low["n"] + high["rmse"] ** 2 * high["n"]) / 27
                )
                assert abs(pooled - item["rmse"]) < 1.0e-8
    assert read("losses")["advance"]["series"] == {
        "over_constant": True,
        "over_combined": True,
    }
    print(
        "One-pipe head support and grouped errors checked. Field validation remains separate."
    )


def maps():
    base = read("ownership")
    intervals = read("intervals")
    faces = read("face_stats")
    roles = read("bridge")
    launch = read("launch")
    active = roles["reciprocal_across_meshes"]
    assert active == [442, 464, 528]
    assert len(intervals["broad_support"]) == 11
    assert launch["supported"]["axis_native"]["best"]["set"] == "442,464,528"
    assert launch["supported"]["face_native"]["best"] is None
    a = read("aircheck")
    assert a["input"] == digest("flight.json")
    for study in a["cases"].values():
        assert all(q["eligible"] for q in study["reference"].values())
        assert study["links"]["0.0"]["0"]["joined"]
    assert all(
        u["center"]["fraction"] == 1 for u in a["profiles"]["native"]["tests"].values()
    )
    for grid, g in base["cases"].items():
        coverage = intervals["cases"][grid]
        assert g["count"] == coverage["count"] == 553
        assigned = g["allocated"]
        assert (
            len(assigned["owned"]) == 47
            and len(assigned["cuts"]) == 25
            and len(assigned["junctions"]) == 0
        )
        current = coverage["total"]["current"]
        for mode in ["missing_wet", "overlap_wet"]:
            source = sum(v["current"][mode] for v in coverage["channels"].values())
            assert abs(current[mode] - source) < 1.0e-5
        details = faces["cases"][grid]
        assert len(details["control"]["old_represented"]) == 25
        assert details["split"]["misaligned_m"] < details["control"]["misaligned_m"]
        assert (
            details["exact"]["unsupported_new"]
            and len(details["guarded"]["old_represented"]) < 25
        )
        restored = sum(
            coverage["channels"][str(k)]["current"]["missing_wet"] for k in active
        )
        for proposal in roles["groups"]["reciprocal"][grid].values():
            assert proposal["nodes_added"] == len(active)
            assert (
                proposal["unchanged_old_cuts"]
                and not proposal["changes_to_existing_faces"]
            )
            assert all(record["eligible"] for record in proposal["rows"].values())
            assert (
                abs(
                    current["missing_wet"] - restored - proposal["exact"]["missing_wet"]
                )
                < 1.0e-6
            )
            assert proposal["exact"]["overlap_wet"] == current["overlap_wet"]
            assert proposal["sample"]["overlap_wet"] > current["overlap_wet"]
            assert restored > 0.5 * current["missing_wet"]
        for k in active:
            row = read("chainage")["grids"][grid]["bridges"][str(k)]
            assert (
                row["supported"]
                and row["width_conflict_m"] <= row["equivalence_tolerance_m"]
            )
            ratios = row["cases"]["projected"]
            assert (
                abs(
                    row["input_m"] * ratios["normalized_gradient"]
                    - ratios["transport_m"]
                )
                < 1.0e-8
            )
        print(
            grid,
            len(active),
            "reciprocal candidate branches and",
            len(assigned["cuts"]),
            "unchanged cuts.",
        )


def transport():
    cases = read("balance")
    assert cases["configured"] == 162
    failed = 0
    for key, panel in cases["tests"].items():
        for step in ("15", "7.5"):
            z = panel[step]
            assert (
                z["relative"] < 1.0e-9
                and z["minimum_volume_m3"] > 0
                and z["minimum_mass"] >= 0
            )
            assert z["omitted_return_error_m3"] > 0 or key == "still"
        f = panel["files"]
        assert f["predicted_crossing_error_max"] <= f["float_roundtrip_bound"] + 1.0e-12
        assert f["net_parent_virtual_error"] < 1.0e-12
        failed += int(not f["within_exact_threshold"])
    assert failed == 3
    t = read("tracker")
    for k, r in t["transit"].items():
        assert r["max_balance_error"] < 1.0e-9 and r["trials"] == 72
        assert r["failures"] == (36 if k == "overwrite" else 0)
    for k, r in t["slack"].items():
        assert r["cases"] == 27 and r["ok"] == (k != "child")
        assert r["max_error"] > 0.45 if k == "child" else r["max_error"] == 0.0
    print(
        "Field precision limits, exact conservation, wrong handoffs and false barriers retained."
    )


if __name__ == "__main__":
    locks()
    gates()
    maps()
    transport()
