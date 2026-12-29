"""Independently reproduce the station and velocity screens from compact evidence."""

import json
from hashlib import sha256
from math import isclose, sqrt
from pathlib import Path
from statistics import mean

GRIDS = (200, 100)
PERIODS = ("continuous", "pia")
MASKS = ("paired", "both_00")


def read(name):
    return json.loads(Path(name + ".json").read_bytes())


def digest(file):
    p = Path(file)
    assert p.name == file
    return sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify(name):
    r = read(name)
    for p in MASKS:
        rms = mean(site[p]["rmse"] for site in r["stations"].values())
        assert isclose(rms, r["mean_rmse"][p], abs_tol=1.0e-10)
    for panel in r["probes"].values():
        f = panel["extreme"]
        assert isclose(
            abs(f["face_discharge_m3s"]) / f["area_m2"],
            panel["peak_ms"],
            abs_tol=1.0e-9,
        )
        assert isclose(
            f["mean_head_m"] - f["acceleration_head_m"] - f["drag_head_m"],
            f["linear_momentum_error_m"],
            abs_tol=1.0e-10,
        )
        for i in (0, 1):
            budget = (
                f["volume_change_m3s"][i]
                + f["net_out_m3s"][i]
                - f["gate_supply_m3s"][i]
                + f.get("out_to_shallows_m3s", [0.0, 0.0])[i]
            )
            assert abs(budget - f["water_error_m3s"][i]) < 1.0e-8
            assert abs(budget) < 1.0 / 150.0
    assert isclose(
        r["hydraulics"]["max_face_speed_ms"],
        max(p["peak_ms"] for p in r["probes"].values()),
        abs_tol=1.0e-9,
    )
    if "crossings" in r:
        c = r["crossings"]
        assert c["max_budget_error_m3"] < 1.0 and c["maximum_sum_m3s"] < 1.0e-6
        assert c["minimum_power_W"] >= -1.0 and c["maximum_replay_abs_eta_m"] <= 3.0
    if "volume_model" in r:
        v = r["volume_model"]
        assert v["minimum_passive_volume_m3"] > -1.0e-5
        assert v["max_mass_error_m3"] < 0.01
    return r


def comparisons(label):
    decision = read("decision-" + label)
    parent = label in ("crosslag", "crossopen", "throats")
    okay = True
    extra = True
    for period in PERIODS:
        checks = []
        wave = {}
        for dx in GRIDS:
            key = f"{period}-{dx}"
            r = verify(label + "-" + key)
            b = verify("ref-" + key)
            assert b["supported"] and b["largest_difference"] < 1.0e-5
            p = decision["cases"][period]["panels"][str(dx)]
            h, base = r["hydraulics"], b["hydraulics"]
            x = r["probes"]["scored"]
            old = b["probes"]["scored"]
            u = x["peak_ms"]
            wave[dx] = u
            stage = True
            for m in MASKS:
                site = []
                for k in b["stations"]:
                    a = r["stations"][k][m]
                    control = b["stations"][k][m]
                    assert a["n"] == control["n"]
                    site.append(a["rmse"] - control["rmse"])
                    if parent:
                        prior = read("lag-" + key)["stations"][k][m]["rmse"]
                        extra = extra and a["rmse"] - prior <= 0.01
                stage = stage and max(site) <= 0.02 and mean(site) <= 0.01
            if label in ("crosslag", "crossopen"):
                extra = (
                    extra
                    and r["mean_rmse"]["paired"]
                    <= read("overspill-" + key)["mean_rmse"]["paired"]
                )
            assert (
                h["net_storage_fraction_prism"] < 0.001
                and h["max_abs_flow_shut_m3s"] < 0.01
            )
            assert h["worst_signed_power_w"] >= -1.0
            passed = all(
                (
                    stage,
                    h["starts"] == base["starts"],
                    h["first_closed"] == base["first_closed"],
                    abs(h["mean_scored_prism_m3"] / base["mean_scored_prism_m3"] - 1.0)
                    < 0.05,
                    u <= 8.0,
                    x["max_reference_froude"] <= 1.0,
                    dx != 100 or u <= 0.8 * old["peak_ms"],
                    h["min_cell_volume_m3"] > 0.0,
                    r["decision"]["passes"],
                    max(
                        abs(v["extreme"]["linear_momentum_error_m"])
                        for v in r["probes"].values()
                    )
                    < 1.0e-7,
                )
            )
            assert p["passed"] == passed
            checks.append(passed)
        same = abs(wave[100] / wave[200] - 1.0) <= 0.2
        success = all(checks) and same
        assert decision["cases"][period]["passed"] == success
        okay = okay and success
    assert decision["passed"] == okay
    if parent:
        assert read("compare-" + label)["passed"] == (okay and extra)
    print(label, "development screen", okay and extra)


def transfer():
    report = read("repeat-evidence")
    assert not report["complete_transfer"] and report["spring"] == "unsupported"
    for period in ("autumn", "pia"):
        ok = True
        speed = {}
        for dx in GRIDS:
            candidate = verify(
                ("repeat-crosslag-" if period == "autumn" else "refine-pia-") + str(dx)
            )
            base = verify(
                ("repeat-instant-" if period == "autumn" else "crosslag-pia-") + str(dx)
            )
            case = report["cases"][str(dx)][period]
            for mask in MASKS:
                for k in base["stations"]:
                    difference = (
                        candidate["stations"][k][mask]["rmse"]
                        - base["stations"][k][mask]["rmse"]
                    )
                    assert abs(difference - case["sites"][mask][k]) < 1.0e-9
            if period == "autumn":
                for x in (candidate, base):
                    for s in x["stations"].values():
                        all_days = s["daily"].values()
                        n = sum(t["n"] for t in all_days)
                        assert n == s["paired"]["n"]
                        score = sqrt(sum(t["n"] * t["rmse"] ** 2 for t in all_days) / n)
                        assert isclose(score, s["paired"]["rmse"], abs_tol=1.0e-9)
            speed[dx] = candidate["probes"]["scored"]["peak_ms"]
            assert isclose(speed[dx], case["speed"])
            ok = ok and all(case["checks"].values())
        assert report["numerical_pass"][period] == (
            ok and abs(speed[100] / speed[200] - 1.0) <= 0.2
        )
        print(period, "time or transfer screen", report["numerical_pass"][period])


def main():
    assert __debug__
    manifests = sorted(Path().glob("*.sha256"))
    for p in manifests:
        for line in p.read_text().splitlines():
            h, f = line.split("  ", 1)
            assert digest(f) == h, f
    print(len(manifests), "registered manifests verified")
    for dx in GRIDS:
        site = read("owners")["grids"][str(dx)]
        assert site["continuous"]["mean_aperture_ratio"] >= 5.0
        trial = read("below")["grids"][str(dx)]
        assert trial["failed"] and trial["maximum_after_m3s"] == 0.0
        assert trial["saddles_m"] == [-3.0]
    for label in (
        "submerged",
        "lag",
        "lateral",
        "throats",
        "overspill",
        "crosslag",
        "crossopen",
    ):
        comparisons(label)
    transfer()
    print("Hydraulic and station checks passed")


if __name__ == "__main__":
    main()
