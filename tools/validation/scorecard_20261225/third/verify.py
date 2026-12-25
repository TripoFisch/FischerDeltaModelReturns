"""Recompute comparisons from unrounded scores and test budget and data guards."""

import json
import math
import os
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))


def read(name):
    def fail(token):
        raise ValueError(token)

    return json.loads((ROOT / (name + ".json")).read_bytes(), parse_constant=fail)


def verify():
    for label, expected in [("puget", 67), ("confirm", 144), ("release", 144)]:
        obj = read(label)
        scores = obj["scores"]
        unique = {(r["date"], r["station"], r["delay"], r["lead"]) for r in scores}
        assert len(unique) == len(scores)
        n = won = 0
        for r in scores:
            t, c, p = map(r.get, ["table", "corrected", "persistence"])
            assert t["n"] == c["n"] == p["n"] and math.isclose(
                r["coverage"], c["n"] / 336
            )
            win = r["coverage"] >= 0.9 and all(
                c[k] < t[k] for k in ("rmse", "centered")
            )
            assert r["passes"] == win
            if r["delay"] <= 60 and r["lead"] <= 3:
                n += 1
                won += win
        assert n == obj["total"] and won == obj["passed"] == expected
    assert len({r["date"] for r in scores}) == 8 and n == 144
    assert min(r["coverage"] for r in scores) >= 335 / 336
    assert sum(r["passes"] for r in scores if r["delay"] == 90) == 72
    for wait, h in product([30, 60, 90], [1, 2, 3]):
        cases = [s for s in scores if (s["delay"], s["lead"]) == (wait, h)]
        assert len(cases) == 24
        print(
            "minutes/lead",
            wait,
            h,
            "centred and absolute cm, table vs corrected",
            np.median(
                [
                    [
                        s[x][k] * 100
                        for k in ("centered", "rmse")
                        for x in ("table", "corrected")
                    ]
                    for s in cases
                ],
                axis=0,
            ).round(2),
        )
    storm = read("storm")
    assert not any(storm["gap_checks"].values())
    assert storm["frozen_01407081"]["observed"] is None
    assert storm["frozen_01407081"]["peak_only"]["difference_m"] < -0.4
    assert storm["continuous_peak"][0] == "2012-10-30T00:42:00Z"
    assert storm["annual_peak"]["time_of_day"] == "00:42:00+00:00"
    assert storm["frozen_01406710"]["wind"]["lag_min"][1] == 30
    for k in ("frozen_01406710", "dec", "jan", "high_water"):
        r = storm[k]
        p = r["wind"]
        assert p["n"] == r["plain"]["n"]
        a, b, c = p["lag_min"]
        assert r["passes"] == (
            abs(p["delta_m"]) <= 0.1
            and abs(b) <= 15
            and max(abs(a), abs(c)) <= 30
            and p["rmse"] < r["plain"]["rmse"]
        )
        assert r["passes"] == (k in ("dec", "jan"))
    for period, d in read("port").items():
        assert abs(d["datum_delta_m"] - 0.147) < 1e-6
        for case in ("control", "both", "storage"):
            assert all(x["n"] > 1300 for x in d[case].values())
        for trial in ("level", "slot", "advective"):
            s = read("salt_" + period + "_" + trial)
            assert all(s[x]["area"]["all"]["n"] > 1330 for x in ("lo", "up"))
        base = read("salt_" + period + "_level")
        slot = read("salt_" + period + "_slot")
        for layer in ("lo", "up"):
            a, b = (r[layer]["area"]["all"] for r in (base, slot))
            assert a["n"] == b["n"] and (b["rmse"] < a["rmse"]) == (period == "autumn")
    for loc in ("maas_faces", "boerengat"):
        for r in read(loc)["faces"].values():
            assert min(x["n"] for x in r["scores"].values()) >= 1143
            assert r["exchange_residual_psu_m3"] < 1e-6
    fish = read("fish")
    assert len(fish["observed"]) == 14 and fish["choice"] == "joint"
    for r in fish["by_model"].values():
        assert r["holdout"]["n"] == 8 and r["pre_recovery"]["n"] == 3
    for arm in ("reference", "local"):
        r = read("pulse")[arm]
        series = [r["evolution"][str(k)] for k in (14, 30, 60, 75)]
        assert all(abs(s["budget"]) < 1e-10 for s in series)
        assert np.all(np.diff([s["fraction_retained"] for s in series]) < 0)
    for variant in ("scheldt", "storage", "scheldt_storage"):
        rejected = []
        for name, r in read(variant).items():
            if name.endswith("allocation"):
                assert all(
                    abs(sum(x["weights"].values()) - 1) < 1e-8 for x in r.values()
                )
            elif name.endswith(("pia", "ordinary")):
                if "rejected" in r:
                    assert variant == "scheldt_storage" and name.endswith("ordinary")
                    rejected.append(name)
                    continue
                assert r["max_abs_q_closed"] == 0 and r["closures"] == int(
                    name.endswith("pia")
                )
        if variant == "scheldt_storage":
            assert sorted(rejected) == ["0.0ordinary", "1.5ordinary"]
    for s in ("strait", "strait_route"):
        for grid in read(s).values():
            for k, v in grid.items():
                if k != "sections":
                    assert max(v["relative_water_salt_error"]) < 1e-10
    sign = read("sign")
    assert sign["lodos_reduced_south_outflow"]
    assert (
        sign["ne_14ms_wind"]["upper_flux_m3_s_south"]
        > sign["normal_steric_0p30m"]["upper_flux_m3_s_south"]
    )
    for dx in (100, 200):
        r = read("junctions_" + str(dx))
        assert (
            abs(r["mass_closure_conservative_mol"]) < 2e-9
            and r["largest_junction_imbalance_mol"] < 1e-12
        )
    for v in ("oct", "dec"):
        for r in read("meters")[v].values():
            assert r["local"]["n"] == r["baseline"]["n"] and r["local"]["signed_r"] > 0
    for p in ("earlier", "later"):
        group = read("outlets")[p]
        assert all(r["largest_gate_flow_m3s"] == 0 for r in group.values())
        for gauge in ("07381590", "07381600", "07374525"):
            assert len({r[gauge]["n"] for r in group.values()}) == 1
            if gauge != "07374525":
                for profile in ("early", "all"):
                    assert group[profile][gauge]["rmse"] < group["base"][gauge]["rmse"]
    print(
        "Verified live arithmetic, paired clocks, crest coverage, direction, closures and budgets."
    )


if __name__ == "__main__":
    verify()
