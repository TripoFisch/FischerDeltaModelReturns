"""Consistency checks for this replay snapshot. These are not skill thresholds."""

import json
import math

import numpy as np
from rerun import CASES
from support import OUT


def read(name):
    return json.loads(
        (OUT / f"{name}.json").read_bytes(),
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)),
    )


def main():
    m = read("mississippi")
    assert m["coverage_pass"] and m["gate"]["largest_gate_flow_m3s"] == 0
    for sid in ("07374525", "07381590", "07381600"):
        assert m["gate"][sid]["n"] == m["ungated"][sid]["n"]
    b = read("bosporus")
    assert b["ends_sw"]["wind_east_north"][1] > 0 > b["ends_ne"]["wind_east_north"][1]
    for row in b.values():
        assert (
            max(row["relative_water_salt_error"]) < 1e-10
            and row["unstable_cell_steps"] == 0
        )
    for season in ("flood", "autumn"):
        for case in CASES:
            d = read(f"benicia_{season}_{case}")
            assert d["lo"]["n"] == d["up"]["n"] == 1344
            assert d["lo_last5"]["n"] == 480
    assert read("benicia_flood_narrow")["lo"]["n"] == 1344
    lek = read("lekhaven")
    assert len(lek) == 12
    for d in lek.values():
        assert d["exchange_residual_psu_m3"] < 1e-6
        assert (
            min(d["scores"]["rotterdam.lekhaven_" + z]["n"] for z in ("-250", "-700"))
            > 1100
        )
    fish = read("lake658")["whitefish_535mm_verbatim_chaoborus_test"]
    for key in ("spawn_only", "clearance_only"):
        e = (
            np.array(fish[key]["pred_2008_2015_ng_g"])
            - fish["obs_whitefish_535mm_2008_2015_ng_g_ww"]
        )
        assert (
            len(e) == 8
            and abs(
                np.sqrt(np.mean(e**2)) - fish[key]["recovery_8yr_2008_2015_rmse_ng_g"]
            )
            < 0.015
        )
    for reg in ("columbia", "puget-sound"):
        d = read(reg)
        assert d["selection"] == min(d["early"], key=lambda a: a["median_m"])["n"]
        for row, key in zip(d["later"], ["baseline", "trial"], strict=True):
            assert math.isclose(
                read(reg + "_paired")[key]["median_m"], row["median_m"], abs_tol=1e-9
            )
            for pair in row["scores"].values():
                assert pair["model"]["n"] == pair["reference"]["n"] >= 1142
    for suffix in ("", "_trial"):
        assert len(read("c142" + suffix)["models_inside_jetties_15_30_60_180min"]) == 4
        assert (
            read("c145" + suffix)["fischer_1965_green_duwamish_replay"][
                "cherry_street_distinct_tidal_passages_detected"
            ]
            == 3
        )
    for t in read("skagit").values():
        assert abs(t["relative_mass_error"]) < 1.0e-6
        assert math.isclose(
            t["retained_m3"] + t["north_m3"] + t["south_m3"],
            t["introduced_m3"],
            rel_tol=1e-6,
        )
    z = read("zeeland")
    assert z["pia_legacy"]["closures"] == 0 and z["ordinary_stage"]["closures"] == 0
    for key in ("pia_warning", "pia_stage"):
        assert z[key]["closed_steps"] > 0 and z[key]["max_abs_q_closed"] < 1e-9
    k = read("kills")
    for sid, site in k["later"].items():
        assert (
            site["weight"] == k["earlier"][sid]["weight"] and site["max_q_error"] < 1e-9
        )
        assert site["scores"]["held_operator"]["all"]["n"] > 3500
    for obs in read("setup")["frozen_c0_outer_bight_eyewall"].values():
        assert obs["peak_covered"] == (obs["base"]["observed_peak"] is not None)
        assert obs["base"]["n"] == obs["wind"]["n"]
    for row in read("newark").values():
        a = row["shooters_into_arthur_kill_advective_mol"]
        assert abs(a["mean_flow"] + a["covariance"] - a["net"]) < 1e-9
        assert abs(row["mass_closure_conservative_mol"]) < 1e-6
    print("All ten rows checked for consistency. Release grades are unchanged.")


if __name__ == "__main__":
    main()
