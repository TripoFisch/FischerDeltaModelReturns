"""Verify the public numerical evidence. No original fields or network required."""

import json
import sys
from pathlib import Path


def require(passed, why):
    if not passed:
        raise ValueError(why)


def read(source, key):
    item = source / (key + ".json")

    def reject(value):
        raise ValueError("invalid number " + value)

    return json.loads(item.read_bytes(), parse_constant=reject)


def verify(source):
    receipt = read(source, "receipt_grid")
    require(
        receipt["index"] == "9ac29172448a0cd67a77996aa3badbfd9bc9ceef33b70d302e153c2f8d77a660",
        "unexpected publication",
    )
    require(receipt["availability"] == "2026-12-31T06:37:35Z", "unexpected publication time")
    require([x["lead"] for x in receipt["records"]] == list(range(4, 18)), "sampled leads")
    require(
        all(
            not (q["dry_nodes"] or q["dry_cells"]) and q["wet_depth_min_m"] > 0
            for q in receipt["records"]
        ),
        "incomplete water support",
    )
    require(
        len(receipt["public_objects"]) == 27 and receipt["archive_bytes"] == 307729467,
        "source size",
    )
    require(
        sum(x["bytes"] for x in receipt["public_objects"].values()) == receipt["archive_bytes"],
        "unverified partial fetches",
    )
    require(receipt["layers"] == 20 and receipt["unequal_width_max"] < 1e-14, "vertical levels")
    resolved = read(source, "resolved")
    require(resolved["coverage"]["all"]["included"] == 11740, "footprint count")
    require(resolved["frames"] == 14 and resolved["intervals"] == 13, "water timing")

    def RMS(result, region):
        return result[region]["depth_rms_m_h"]

    original = resolved["water"]
    for region in ("gate", "exterior", "interior"):
        values = [
            RMS(original[m]["fine"], region)
            for m in ("archived", "first_moment", "direct", "fine_nodes")
        ]
        require(values[0] > values[1] > values[2] > values[3] > 0, "comparison order")
    require(
        RMS(original["first_moment"]["fine"], "selected")
        > RMS(original["archived"]["fine"], "selected"),
        "lost negative control",
    )
    require(
        max(
            abs(RMS(x["fine"], k) - RMS(x["original_storage"], k))
            for k in original["archived"]["fine"]
            for x in original.values()
        )
        < 0.001,
        "storage discrepancy",
    )
    transfer = resolved["transfer"]
    require(transfer["edge_11684"]["deep"] and transfer["deep"]["hours"] == 14, "central opening")
    require(
        0 < transfer["deep"]["loss_from_vertical_percent"] < 0.01
        and transfer["deep"]["vertical_velocity_contrast_rms_m_s"] > 0.30,
        "vertical distinction",
    )
    require(max(item["max_signed_error_m3_s"] for item in transfer.values()) < 1e-7, "signed water")
    tr = read(source, "transit")
    require(
        tr["circulation"]["hourly"]["divergence_error_m3_s"] < 1e-6
        and tr["circulation"]["hourly"]["max_abs_change_m_s"] > 0.5,
        "pressure displacement",
    )
    dual = read(source, "check_dual")
    require(
        dual["subtriangles"] == 613584 and dual["steps"] == 27 and dual["checked_cells"] == 262,
        "dual support",
    )
    for entry in dual["verifications"].values():
        require(
            entry["max_subtriangle_error_m3_s"]["max_abs"] < 1e-6
            and entry["max_control_volume_error_m3_s"]["max_abs"] < 1e-6,
            "dual checks",
        )
    speed = read(source, "speed")
    require(
        speed["half_edge"]["linear"]["first"]["active_opposite_when_agreed"] == 69,
        "reversal diagnosis",
    )
    require(
        speed["orientation"]["epsg"] == 26942
        and speed["orientation"]["node_coordinate_error_m"]["max_abs"] < 0.1,
        "axes",
    )
    clipped = read(source, "clipped")
    require(
        clipped["verified"] == clipped["partial"] == 916 and clipped["gate_accepted"] == 6,
        "clipped support",
    )
    require(all(not x["failed"] for x in clipped["verification_m3_s"].values()), "clipped integral")
    location = read(source, "locations")
    require(
        location["active_failures"] == 68 and location["near_sea_500m"] == 57, "geographic check"
    )
    bounds = read(source, "check_bounds")
    limited = bounds["results"]["limiter_open"]
    require(
        limited["verification_m3_s"] < 1e-6 and limited["guard"]["max_imbalance_m3_s"] < 1e-6,
        "shared corrections",
    )
    require(
        limited["reversed_half_edges_events"] == 0 and not limited["reversed_coarse_edges"],
        "active water directions",
    )
    require(
        limited["full"]["material_changes"] == 38 and limited["gate"]["material_changes"] == 0,
        "material changes",
    )
    require(
        RMS(limited["clipped"], "interior")
        < RMS(bounds["results"]["limiter_closed"]["clipped"], "interior"),
        "bank hypothesis outcome",
    )
    for region in ("gate", "interior", "exterior"):
        require(
            RMS(bounds["comparison"]["limiter_open"]["water"], region)
            < RMS(bounds["comparison"]["fine_nodes"]["water"], region),
            "broad numerical condition",
        )
    profile = read(source, "depth_check")
    require(profile["leads"] == [4, 8, 12, 16], "profiles")
    require(
        max(x["median"]["layer_water_error_m3_s"]["max_abs"] for x in profile["stats"].values())
        < 1e-6,
        "profile sum",
    )
    combo = read(source, "joint_check")
    require(
        combo["first_frame_match"] and sum(x["fixed_infeasible"] for x in combo["limits"]) == 23,
        "infeasible count",
    )
    require(sum(x["disjoint"] for x in combo["limits"]) == 0, "envelopes")
    checks = combo["methods"]["adjusted"]["checks"]
    require(
        checks["violation"] == checks["paired_fine_reversals"] == checks["gate_reversals"] == 0
        and checks["coarse_reversals"] == 6,
        "projected layer limits",
    )
    require(
        checks["imposed_mean_error_m3_s"] < 1e-6 and checks["original_mean_difference_m3_s"] > 0.4,
        "adjusted and locked means",
    )
    require(
        combo["methods"]["layerwise"]["checks"]["imposed_mean_error_m3_s"] > 80,
        "independent limit failure",
    )
    circuit = read(source, "check_circulation")["frames"]
    require(
        [x["active"] for x in circuit] == [0, 0, 6, 0]
        and circuit[2]["conflicts"][0]["edge"] == 18159,
        "activation site",
    )
    active = read(source, "active")
    require(active["profiles"][2]["opposing_layers"] == 12, "trace disagreement")
    details = active["detail"]
    require(details["max_diagonal_response"] < 1e-10, "diagonal support")
    left, right = details["adjacent"]
    require(left["inferred_common_m3_s"] * right["inferred_common_m3_s"] < 0, "ambiguous storage")
    full = details["trials"]["direct"]
    require(
        all(full[k]["status"] == "PrimalInfeasible" for k in ("circulation", "sector")),
        "fixed means",
    )
    free = full["free_mean"]
    require(
        free["check"]["active"] == 0
        and free["check"]["gate_error_m3_s"] < 1e-6
        and free["check"]["budget_error_m3_s"] < 1e-6
        and free["new_mean_m_s"] < 0
        and min(free["signed_m_s"]) > 0.1,
        "free case distinction",
    )
    return "Verified 12 reports, 14 water frames and 4 profile checks. No measured forecast score."


if __name__ == "__main__":
    print(verify(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent))
