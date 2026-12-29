"""Offline numerical audit. Requires only Python, NumPy and these evidence files."""

import argparse
import json
import math
from hashlib import sha256
from pathlib import Path

import numpy as np


def content(name):
    return json.loads(Path(name + ".json").read_bytes())


def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def verify_hashes(skip):
    for name in sorted(Path(".").glob("*.sha256")):
        if name.name == "validation.sha256" and skip:
            continue
        for line in name.read_text().splitlines():
            digest, file = line.split("  ", 1)
            assert Path(file).name == file
            if name.name == "wave-first.sha256" and file == "harmonic.py":
                body = (
                    Path(file)
                    .read_bytes()
                    .replace(
                        b"np.zeros_like(g.storage, dtype=float)",
                        b"np.zeros_like(g.storage)",
                    )
                )
                assert sha256(body).hexdigest() == digest
            else:
                assert sha(file) == digest, (name.name, file)
    print("Pre-score script and input-receipt checks passed.")


def check_geometry():
    surface = content("terrain")["surfaces"]["0.0"]
    for trial in content("profiles").values():
        row = trial["levels"]["0.0"]
        assert abs(row["total_area_m2"] - surface["area_m2"]) < 1.0e-4
        assert abs(row["total_m3"] - surface["stored_m3"]) < 0.01
    for trial in content("footprint-inputs").values():
        row = trial["levels"]["0.0"]
        assert abs(row["total_area_m2"] - surface["area_m2"]) < 1.0e-3
        assert abs(row["total_m3"] - surface["stored_m3"]) < 1.0
    for trial in content("partitions").values():
        assert trial["sum"]["nominal_area_m2"] == surface["area_m2"]
    geometry = content("geometry-audit")["channels"]
    assert len(geometry[-1]["sections"]) == 12
    assert len({x["raw_origin_at_m"] for x in geometry[-1]["sections"]}) == 1
    print("Survey partitions, profiles, means and refinement volumes agree.")


def check_modes():
    ref = content("propagation")["continuous-current"]["joint"]["measured"]
    [outside] = [k for k in ref if k.endswith("buiten")]
    amp = ref[outside]["amplitude_m"]
    omega = 2.0 * np.pi / (12.4206 * 60.0)

    def response(x):
        return complex(x["real"], x["imag"])

    for dx in (100, 200):
        name = f"harmonic-{dx}"
        first = content("wave-first")[name + ".json"]
        for k, v in first["response"].items():
            assert v["conservation"]["admissible"] == (v["condition"] == "open")
        main = content(name)["response"]
        assert len(main) == 6
        for v in main.values():
            assert v["converged"] and v["conservation"]["admissible"]
        row = content("effective-harmonic")
        for name, trial in row["solutions"][str(dx)]["response"].items():
            assert trial["converged"] and trial["conservation"]["admissible"]
            value = []
            for k, item in trial["relative_to_entrance"].items():
                target = ref[k]["amplitude_m"] * np.exp(
                    -1j * omega * ref[k]["delay_from_mouth_min"]
                )
                value.append(abs(response(item) * amp - target) / np.sqrt(2.0))
            expected = row["checks"][name]["comparison"][
                f"{dx}_joint_relative_to_entrance"
            ]["mean_m"]
            assert abs(np.mean(value) - expected) < 1.0e-10
    assert all(
        r["admissible"]
        for r in content("harmonic-comparison")["equations_and_mesh"].values()
    )
    assert all(
        r["admissible"] for r in content("effective-harmonic")["checks"].values()
    )
    print(
        "Initial pressure failure, rechecked mass and power, and independent harmonic RMS verified."
    )


def check_accuracy():
    meta = content("pairing")
    assert sha("paired-sums.npz") == meta["sums_sha256"]
    cube = np.load("paired-sums.npz", allow_pickle=False)["terms"]
    assert list(cube.shape) == meta["axis_order"] and len(cube) == len(meta["series"])
    comparisons = 0
    previous = None
    for info, terms in zip(meta["series"], cube, strict=True):
        if info["report"] != previous:
            previous = info["report"]
            report = content(previous)
        row = (
            report[str(info["step"])] if previous.startswith("validation-") else report
        )[info["label"]]
        totals = terms.sum(axis=2)
        for j, clock in enumerate(meta["masks"]):
            rms = []
            for i, station in enumerate(meta["stations"]):
                n, total, absolute, squared = totals[i, j]
                actual = row["stations"][station][clock]
                assert int(n) == actual["n"] and n > 0.0
                err = math.sqrt(squared / n)
                rms.append(err)
                for key, value in [
                    ("bias", total / n),
                    ("mae", absolute / n),
                    ("rmse", err),
                    ("centered", math.sqrt(max(0.0, squared / n - (total / n) ** 2))),
                ]:
                    assert abs(actual[key] - value) < 1.0e-8, (
                        info,
                        station,
                        clock,
                        key,
                    )
                comparisons += int(n)
            assert abs(np.mean(rms) - row["mean_rmse"][clock]) < 1.0e-8
    print(
        f"{len(cube)} completed replay entries, {len(meta['failures'])} failed entries."
    )
    print(
        f"{comparisons} paired terms across methods and overlapping masks, counted with repetition."
    )


def check_resolution():
    revisions = content("refinement")
    assert all(not x["fine"]["full_series_pass"] for x in revisions[:-1])
    assert revisions[-1]["fine"]["full_series_pass"]
    fresh = content("footprint-checks")
    assert fresh["bisect_braid0full_geometry"]["passed"]
    assert not any(v["passed"] for k, v in fresh.items() if k.startswith("halved_"))
    v = content("iteration-check")
    assert max(v["paired"]["maximum_stage_change_m"].values()) < 1.0e-5
    assert v["paired"]["largest_change_over_peak_exchange"] < 1.0e-4
    assert v["accelerated"]["max_local_l1_m3"] < 1.0
    assert content("pressure-tests")["standing_wave"]["max_energy_relative"] < 1.0e-9
    print(
        "Geometry comparison, hydraulic-only refinement contrast and accelerated solve verified."
    )


def validation():
    summary = content("validation-summary")
    candidate = content("selected")
    assert candidate["choice"] == candidate["ordered"][0] == summary["candidate"]
    assert summary["frozen_sha256"] == sha("validation.sha256")
    outcomes = []
    for name, row in summary["periods"].items():
        if "failure" in row:
            assert not row["passed"]
            outcomes.append(False)
            print(name, "unsupported")
            continue
        series = content("validation-" + name)
        correct = True
        for dt, items in series.items():
            c = items["candidate"]
            b = items["current"]
            e = items["exterior"]
            met = min(c["minimum_strict_coverage"], c["minimum_coverage"]) >= 0.9
            for clock in ("paired", "both_00"):
                met &= c["mean_rmse"][clock] <= 0.99 * b["mean_rmse"][clock]
                met &= c["mean_rmse"][clock] < e["mean_rmse"][clock]
                for k, r in c["stations"].items():
                    v = r[clock]
                    u = b["stations"][k][clock]
                    assert v["n"] == u["n"] == e["stations"][k][clock]["n"]
                    met &= v["rmse"] <= 1.05 * u["rmse"]
            h = c["hydraulics"]
            ref = b["hydraulics"]
            met &= (
                h["starts"] == ref["starts"]
                and h["first_closed"] == ref["first_closed"]
            )
            met &= (
                h["max_abs_flow_shut_m3s"] < 0.01
                and h["net_storage_fraction_prism"] < 0.001
            )
            met &= (
                h["worst_signed_power_w"] >= -1.0
                and h.get("pool_worst_signed_power_w", 0.0) >= -1.0
            )
            met &= (
                h.get("min_pool_volume_m3", 1.0) >= 0.0
                and h.get("min_channel_average_section_m2", 1.0) > 0.0
            )
            met &= (
                h.get("min_cell_volume_m3", 1.0) > 0.0
                and h.get("n_steps_negative_cell", 0) == 0
            )
            assert met == items["decision"]["passes"]
            correct &= met
            print(
                name,
                dt,
                "s",
                round(b["mean_rmse"]["paired"], 6),
                "m control",
                round(c["mean_rmse"]["paired"], 6),
                "m candidate",
                met,
            )
        assert row["passed"] == correct
        outcomes.append(correct)
    assert summary["all_pass"] == all(outcomes)
    print("Validation outcomes verified independently of trial ranking.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--development", action="store_true")
    options = parser.parse_args()
    verify_hashes(options.development)
    check_geometry()
    check_modes()
    check_resolution()
    if not options.development:
        check_accuracy()
        validation()
