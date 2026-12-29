"""Summarize what the hydraulic solver sees, including fallback sections."""

import numpy as np
from fdmr_plugins import open_network as native
from zeenetwork import component, drive

from harness import TARGETS, control, development, diagnose, save


def characteristics(s, z):
    x = np.array(s["z"])
    w = np.array(s["w"])
    if z <= x[0]:
        return 0.0, 0.0
    knots = np.r_[x[x < z], z]
    width = np.interp(knots, x, w)
    return float(np.trapezoid(width, knots)), float(width[-1])


def channel(c, reader=None):
    secs = c["sections"]
    stems = {s["at_m"]: s for s in secs}
    shape = []
    n = len(secs)
    dx = c["length_m"] / (n - 1)
    for j, s in enumerate(secs):
        origin = s
        seen = set()
        while "from_m" in origin and "from_channel" not in origin:
            assert origin["from_m"] not in seen
            seen.add(origin["from_m"])
            origin = stems[origin["from_m"]]
        if "from_channel" not in origin:
            assert all(origin[k] == s[k] for k in ["z", "w", "p"])
        a, w = characteristics(s, 0.0)
        if reader:
            for h in (-1.5, 0.0, 1.5):
                assert abs(reader(j, h) - characteristics(s, h)[0]) < 1.0e-5
        assert a > 0 and w > 0
        shape.append(
            {
                "section": j,
                "distance_m": s["at_m"],
                "assigned_from_m": s.get("from_m"),
                "source_m": origin["at_m"],
                "external_donor": origin.get("from_channel"),
                "bank_to_bank_m": s.get("bank_to_bank_m"),
                "min_bed_m": min(s["z"]),
                "raw_origin_at_m": origin.get("from_m", origin["at_m"]),
                "width_m": w,
                "wet_area_m2": a,
                "hydraulic_depth_m": a / w,
                "long_wave_speed_ms": np.sqrt(9.81 * a / w),
            }
        )
    profiles = {}
    for h in [-1.5, 0.0, 1.5]:
        a, w = np.array([characteristics(s, h) for s in secs]).T
        profiles[str(h)] = {
            "volume_m3": np.trapezoid(a, dx=dx),
            "plan_m2": np.trapezoid(w, dx=dx),
        }
    return {
        "length_m": c["length_m"],
        "nominal_dx_m": dx,
        "identity": c["id"],
        "sections": shape,
        "profiles": profiles,
        "uniform_standing_halfcycle_m3": profiles["1.5"]["volume_m3"]
        - profiles["-1.5"]["volume_m3"],
        "kinematic_minutes": np.trapezoid(
            [1.0 / s["long_wave_speed_ms"] for s in shape], dx=dx
        )
        / 60.0,
    }


def geometry():
    _cfg, b = component(300)
    drives, _ = drive("continuous", development("continuous"), 300, None)
    sv = native.solver(drives)
    chunks = []
    for i, c in enumerate(b["channels"]):
        if c["id"].startswith("os-"):

            def query(j, h, i=i):
                return sv.area(i, j, h)

            chunks.append(channel(c, query if hasattr(sv, "area") else None))
    pools = [
        {k: p[k] for k in ("id", "junction", "area_m2", "bed")}
        for p in b["pools"]
        if p["junction"].startswith("os-")
    ]
    assert len(pools) == 2
    totals = {}
    for z in [-1.5, 0.0, 1.5]:
        plan = sum(c["profiles"][str(z)]["plan_m2"] for c in chunks)
        vol = sum(c["profiles"][str(z)]["volume_m3"] for c in chunks)
        a = sum(p["area_m2"] for p in pools if p["bed"] < z)
        v = sum(p["area_m2"] * max(0, z - p["bed"]) for p in pools)
        totals[str(z)] = {
            "channel_volume_m3": vol,
            "pool_volume_m3": v,
            "total_volume_m3": vol + v,
            "channel_area_m2": plan,
            "pool_area_m2": a,
            "total_area_m2": plan + a,
        }
    return {
        "channels": chunks,
        "pools": pools,
        "storage": totals,
        "uniform_standing_halfcycle_m3": totals["1.5"]["total_volume_m3"]
        - totals["-1.5"]["total_volume_m3"],
        "checked_against_native_section_area": hasattr(sv, "area"),
    }


def main():
    info = geometry()
    print("storage", info["storage"]["0.0"], info["uniform_standing_halfcycle_m3"])
    for c in info["channels"]:
        print(
            c["identity"],
            c["kinematic_minutes"],
            len({s["source_m"] for s in c["sections"]}),
            np.mean([s["wet_area_m2"] for s in c["sections"]]),
        )
    save("geometry-audit", info)
    comparisons = {}
    for p in ("continuous", "ordinary"):
        series = development(p)
        for k in ("current", "geometry"):
            t, observed, modeled, _ = control(p, series, 300, k)
            result = diagnose(t, observed, modeled)
            comparisons[f"{p}-{k}"] = result
            for fit in ("joint", "single"):
                outcome = result[fit]
                print(
                    p,
                    k,
                    fit,
                    [
                        (
                            round(outcome["difference"][site]["amplitude_m"], 2),
                            round(outcome["difference"][site]["lag_min"], 1),
                        )
                        for site in TARGETS
                    ],
                )
    save("propagation", comparisons)


if __name__ == "__main__":
    main()
