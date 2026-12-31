"""Offline evidence checks. Run on this directory or a fresh reproduction."""

import json
import sys
from pathlib import Path


def check(ok, note):
    if not ok:
        raise ValueError(note)


def read(base, key):
    def invalid(s):
        raise ValueError("nonfinite number " + s)

    return json.loads((base / (key + ".json")).read_text(), parse_constant=invalid)


def near(v, reference, tol=0.001):
    check(abs(v - reference) < tol, f"unexpected {v}, expected {reference}")


def input_checks(root):
    r = read(root, "corridor_inputs")
    check(
        r["issue_index"] == "9ac29172448a0cd67a77996aa3badbfd9bc9ceef33b70d302e153c2f8d77a660",
        "incorrect issue",
    )
    check(
        r["fdf_sha256"] == "6327023e2ae5b03ec4f1c1ea06f3c3d0fc1c47f2fdfe5bbc88353e1cc35d8aee",
        "incorrect carrier",
    )
    check(
        r["sections_sha256"] == "d3c30fbf4cacdbf3c0c441cb7bef8e3b67d96be1e7da7d0da4c952c2162687ac",
        "incorrect survey",
    )
    check(
        r["published"] == "2026-12-31T06:37:35Z"
        and r["first"] == "2026-12-31T07:00:00Z"
        and r["last"] == "2026-12-31T20:00:00Z"
        and r["frames"] == 14,
        "clock",
    )
    check(r["withheld"] == ["northern_gap"] and r["multiple_owners"] == 8, "route coverage")
    geo = read(root, "route_geometry")
    check(
        geo["sections"] == 49
        and geo["admissible"] == 41
        and geo["maximum_route_point_offset_m"] < 0.35,
        "cross-section support",
    )
    sec = read(root, "route_sections")
    check(len(sec["individual"]) == 41, "lost profiles")
    result = sec["groups"]["san_pablo"]
    near(result["shallow"]["vertical_gross_loss_pct"], 8.7453)
    near(result["core"]["vertical_gross_loss_pct"], 0.0285)
    for key, n in (("san_pablo", 7), ("transfer", 28)):
        v = sec["groups"][key]["all"]
        check(
            v["sections"] == n
            and v["comparison"]["bounded"]["section_error_m3_s"] < 70
            and v["comparison"]["issued"]["section_error_m3_s"] > 2300,
            "section control",
        )
    r = read(root, "regional_check")
    check(r["audit"]["cells"] == 12656 and r["audit"]["intervals"] == 13, "regional support")
    for k, n in (("san_pablo", 1456), ("transfer", 526)):
        group = r["water"][k]
        check(group["all"]["cells"] == n, "changed geographic footprint")
        for label in ("all", "channel", "shallow"):
            q = group[label]["clipped"]
            check(q["bounded"] < q["issued"], "regional residual")
    near(r["water"]["san_pablo"]["all"]["clipped"]["bounded"], 0.53846)
    check(r["storage"]["out_of_table_unit_frames"] == 144, "unsupported stages")


def shores(root):
    g = read(root, "pocket_geometry")
    p = read(root, "pocket_water")
    check(
        g["support"]["count"] == 759 and p["eligible"] == p["verified"] == 741 and not p["failed"],
        "footprint inventory",
    )
    check(
        p["max_area_error_m2"] < 1e-6 and p["max_integral_error_m3_s"] < 1e-6, "area or discharge"
    )
    q = p["results"]["screened_water"]["basin_pablo"]
    check(q["n"] == 71 and q["methods"]["closed"]["improved"] == 70, "supported pockets")
    near(q["methods"]["closed"]["spatial_cancellation_percent"], 96.9613)
    r = read(root, "map_check")
    check(
        r["map"]["regions"]["all"]["changed_base"] == 29
        and r["map"]["regions"]["basin_pablo"]["water"] == [71, 71, 71],
        "map sensitivity",
    )
    check(
        max(v["max_integral_error_m3_s"] for reg in r["transfer"].values() for v in reg.values())
        < 1e-6,
        "unmatched bank transfer",
    )
    i = read(root, "island_check")
    check(i["loops"] == 30 and i["supported"] == 351 and i["total"] == 398, "island contacts")
    f = i["openings"][i["index"]]
    check(f["loop_edges"] == [3, 3] and f["nodes"] == [21573, 21574], "island pair")
    near(f["width_m"], 93.7344)
    near(f["map"]["wet_m"], 66.2816)


def recovery(root):
    r = read(root, "lift_check")
    check(
        r["steps"] == 27 and r["candidates"]["centroid"]["strict"] == {"PrimalInfeasible": 27},
        "unrecorded circulation failures",
    )
    for model in r["candidates"].values():
        check(model["budget_m3_s"] < 1e-6 and model["integral_m3_s"] < 1e-6, "circulation")
    b = read(root, "budget_check")
    check(
        b["focus"]["cell"] == 12448
        and all(a == {"PrimalInfeasible": 27} for a in b["checks"]["exact"].values()),
        "known blockers",
    )
    for test in b["checks"]["tests"].values():
        for key in ("operator", "vertex", "positive", "negative", "halfedge", "external"):
            check(test[key + "_m3_s"] < 1e-6, "pressure closure")
    check(b["checks"]["tests"]["diagonal"]["diagonal_excess"] > 0, "suppressed violation")
    r = read(root, "layer_check")
    check(r["accepted"] == list(range(4, 18)) and r["fragments"] == 6453, "depth support")
    for d in r["checks"].values():
        check(
            d["active_primal"] == 0
            and d["disjoint"] == 0
            and d["vertex_m3_s"] < 1e-6
            and d["max_integral_m3_s"] < 1e-6,
            "water through depth",
        )
    p = r["zones"]["san_pablo_shallow"]
    near(p["joint_shear"]["lost_gross_pct"], 0.33966)
    check(
        p["joint_shear"]["property_rms"]["temperature"]["property"]
        > p["joint_1"]["property_rms"]["temperature"]["property"],
        "missed heat tradeoff",
    )


def connected(root):
    geo = read(root, "dual_geometry")
    volume = read(root, "dual_balance")
    control = read(root, "dual_links")
    flow = read(root, "stream_check")
    check(max(volume["identity"].values()) < 1e-6, "whole-volume identity")
    for key, count, n in [("original", 54120, 7383), ("length", 8170, 703), ("wave", 8170, 700)]:
        verify = geo[key]["assignment"]
        check(verify["seeds"] == count and verify["unassigned"] == 0, "omitted pressure vertices")
        site = volume["runs"][key]["san_pablo"]["all"]
        check(site["supported"] == n and site["common"]["element"] < 0.04, "wet support")
    for key in ["length", "wave"]:
        p = control[key]
        q = flow[key]
        check(
            max(p["errors_m3_s"].values()) < 1e-6 and q["max_closure_m3_s"] < 1e-6,
            "paired transfers",
        )
        check(q["frames"] == 14 and len(q["checks"]) == 4, "unpaired fields")
        for m in q["results"].values():
            for w in m["flow"].values():
                near(w["total_loss_pct"], w["vertical_loss_pct"] + w["horizontal_loss_pct"], 1e-8)
        probe = q["results"]["san_pablo"]
        check(probe["links"] == p["study"]["san_pablo"]["complete_links"], "different links")
        d = probe["property"]["salinity"]["errors"]
        check(
            d["limited_4"]["transfer"] < d["donor_1"]["transfer"] < d["opposed_1"]["transfer"],
            "transport tradeoff",
        )


def cuts(root):
    b = read(root, "boundary_check")
    check(
        len(b["edges"]) == 36 and sum(x["exact_external"] for x in b["edges"]) == 16, "cut topology"
    )
    check(
        len(b["paired"]["all"]["crossings"]) == 25 and len(b["paired"]["exact"]["crossings"]) == 14,
        "boundary groups",
    )
    p = b["pressure"]["basin_suisun"]["element"]
    check(p["peaks"][0]["node"] == 53499 and p["components"]["interior"]["share"] < 0.002, "Suisun")
    arcs = read(root, "path_check")
    zero = [r for r in arcs["paths"] if r["covered_m"] < 1e-6]
    check({v["crossing"] for v in zero} == {51, 295, 542}, "straight gaps")
    near(next(x for x in zero if x["crossing"] == 51)["path"]["max_m"], 8.919)
    j = read(root, "junction_check")
    q = next(r for r in j["results"] if r["junction"] == 46)
    check(
        q["channels"] == [51, 300] and not q["shared"] and q["supported_sweep"], "partial terminal"
    )
    for item in q["instant"]["alternatives"].values():
        check(
            item["max_terminal_error_m3_s"] < 1.0e-6 and item["large_changes"] == item["contacts"],
            "failed velocity control",
        )
    e = read(root, "east_check")
    for k, n in [("-121.9", 9), ("-122.15", 25)]:
        w = e[k]
        check(
            not w["unsupported"] and len(w["selected"]) == n and len(w["series"]["supplied"]) == 13,
            "complete slices",
        )
        check(w["checks"]["element"]["peak_sum_error_m3_s"] < 1.0e-6, "median net")
        a = w["decomposition"]["element"]
        near(a["at_46"]["rms_m3_s"], q["intervals"]["element"]["river_implied"]["rms_m3_s"], 1.0e-6)
    near(e["-122.15"]["decomposition"]["element"]["net"]["rms_m3_s"], 2086.1, 0.1)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    for test in (input_checks, shores, recovery, connected, cuts):
        test(folder)
    print("19 evidence files checked, including unresolved pressure and direction conflicts.")
