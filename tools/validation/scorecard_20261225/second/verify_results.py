"""Check comparisons, signs, water and tracer budgets without tuning a grade."""

import json
import math
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))
PRIOR = HERE.parent / "evidence"


def read(key, directory=RESULTS):
    def nonfinite(token):
        raise ValueError(token)

    return json.loads(
        (directory / (key + ".json")).read_bytes(), parse_constant=nonfinite
    )


def check_trial(a, b):
    if isinstance(a, dict):
        assert set(a) == set(b)
        for key, value in a.items():
            check_trial(value, b[key])
    elif isinstance(a, list):
        assert len(a) == len(b)
        for x, y in zip(a, b):
            check_trial(x, y)
    elif isinstance(a, float):
        assert math.isclose(a, b, rel_tol=1.0e-7, abs_tol=1.0e-7), (a, b)
    else:
        assert a == b, (a, b)


def verify():
    for case in (
        "mississippi",
        "zeeland",
        "columbia",
        "c142",
        "c142_trial",
        "c145",
        "c145_local",
        "c145_trial",
    ):
        check_trial(read(case), read(case, PRIOR))
    for r in read("outlets").values():
        assert r["largest_gate_flow_m3s"] == 0
        assert r["07381590"]["n"] == 1344
    for r in read("reopening").values():
        assert "oosterschelde.roompotsluis.binnen" not in r
        assert (
            r["closures"] == 1 and r["max_abs_q_closed"] == 0 and r["closed_steps"] > 0
        )
    for section in read("transects").values():
        z, w, p, _ = section["section"]
        assert (
            np.all(np.diff(z) > 0)
            and np.all(np.diff(w) >= 0)
            and np.all(np.diff(p) >= 0)
        )
        assert section["area_m2"] > 0
    for season in ("flood", "autumn"):
        for arm in ("all", "drag", "bridge"):
            geo = read(f"strait_{season}_{arm}")
            assert geo["lo_section"]["n"] == geo["up_section"]["n"] == 1344
        for geometry in ("mapped", "slot", "rect"):
            for donor in ("legacy", "donor"):
                case = read(f"bay_{season}_{geometry}_{donor}")
                for sensor, count in [("lo", 1341), ("up", 1339)]:
                    for r in case[sensor].values():
                        assert r["all"]["n"] == (1344 if season == "flood" else count)
                        assert r["last5"]["n"] <= 480
    for season, d in read("port_chicago").items():
        for case in d.values():
            for r in case.values():
                assert r["n"] == (1316 if season == "autumn" else 1344)
                assert r["rmse"] >= r["centered"]
    for name in ("old", "relocated", "mapped", "mapped_river", "braked"):
        for r in read("maas_" + name).values():
            assert r["exchange_residual_psu_m3"] < 1.0e-6
            assert all(
                r["scores"][f"rotterdam.lekhaven_{z}"]["n"] > 1100
                for z in (-700, -500, -250)
            )
            if name != "old":
                assert all("spijkenisse" not in k for k in r["scores"])
    fish = read("length535")["whitefish_535mm_verbatim_chaoborus_test"]
    for name in ("spawn_only", "clearance_only"):
        e = (
            np.array(fish[name]["pred_2008_2015_ng_g"])
            - fish["obs_whitefish_535mm_2008_2015_ng_g_ww"]
        )
        assert (
            len(e) == 8
            and abs(
                np.sqrt(np.mean(e**2)) - fish[name]["recovery_8yr_2008_2015_rmse_ng_g"]
            )
            < 0.02
        )
    for r in read("puget").values():
        assert abs(r["tracer"]["relative_mass_error"]) < 1e-8
        assert 0 < r["tracer"]["north_fraction_of_exited"] < 1
    for name in ("oct", "earlier", "later"):
        for scores in (read("residual")[name]["scores"], read("lead")[name]):
            assert len(scores) == 3
            for station in scores.values():
                assert {r["n"] for r in station.values()} == {1344}
    meters = read("adcp")
    for name in ("oct", "dec"):
        for site, v in meters[name].items():
            for s in ("ebb_gain", "flood_gain"):
                assert v[s] == meters["cal"][site][s] and v[s] > 0
            assert v["bin_estimate"]["total"]["n"] == v["section"]["total"]["n"] > 3950
            assert v["bin_estimate"]["reversed"] == v["section"]["reversed"]
    for roughness in (20, 23, 26, 30):
        d = read(f"sandy_{roughness}")
        for k, r in d["frozen_c0_outer_bight_eyewall"].items():
            assert (r["base"]["crest"] is None) == ("keansburg" in k)
            assert len({r[a]["n"] for a in ("base", "wind", "8530973", "8519483")}) == 1
        assert next(iter(d["january"].values()))["8530973"]["n"] == 1921
    for key in ("300_100", "300_200", "300_400", "150_200", "300_200_wide"):
        r = read("sf6_" + key)
        assert abs(r["mass_closure_conservative_mol"]) < 1.0e-7
        a = r["shooters_into_arthur_kill_advective_mol"]
        assert abs(a["net"] - a["mean_flow"] - a["covariance"]) < 1.0e-8
    for v in read("net_exchange").values():
        assert abs(v["calm"]["net_south"] - 9500) < 160
    runs = list(read("bends").values()) + [
        r[key] for r in read("net_exchange").values() for key in ("calm", "sw", "ne")
    ]
    assert len(runs) == 27
    for case in runs:
        assert max(case["relative_water_salt_error"]) < 1.0e-10
        assert case["unstable_cell_steps"] == 0
    print("All ten rows passed checks on reproducibility, pairing and conservation.")


if __name__ == "__main__":
    verify()
