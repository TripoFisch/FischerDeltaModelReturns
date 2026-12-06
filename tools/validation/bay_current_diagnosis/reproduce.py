"""Offline arithmetic reproduction from extracted public evidence (numpy/h5py).

Run: python source/reproduce.py PATH_TO_EXTRACTED_PAYLOAD --output receipt.json
No original forcing, source server, credentials or network is needed. Native
source acquisition/cache parity remains a separately hash-bound executed receipt.
"""

from pathlib import Path
import argparse, importlib.util, json, sys
import numpy as np


def module(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    r = a.root
    sys.path.insert(0, str(r / "source"))
    native = module("native", r / "source/native_compare.py")
    harmonic = module("harmonic", r / "source/decompose.py")
    controls = module(
        "controls", r / "methods/tools/validation/coastal_current_contest/controls.py"
    )
    count = 0
    maxerror = 0.0

    def equal(expected, actual, path="root"):
        nonlocal count, maxerror
        if isinstance(expected, dict):
            assert expected.keys() == actual.keys(), path
            for k, v in expected.items():
                equal(v, actual[k], path + "/" + str(k))
        elif isinstance(expected, list):
            assert len(expected) == len(actual), path
            for j, (x, y) in enumerate(zip(expected, actual)):
                equal(x, y, path + "/" + str(j))
        elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
            e = abs(expected - actual)
            assert e <= 1e-10, path
            count += 1
            maxerror = max(maxerror, e)
        else:
            assert expected == actual, path

    plan = json.loads((r / "source/plan.json").read_text())
    d, _ = native.load_pairs(r / "legacy")
    old = json.loads((r / "decomposition-r1/results.json").read_text())
    for cell in old["cells"]:
        j = cell["cell"]
        mask = d["mask"][:, j]
        for branch, expected in cell["branches"].items():
            actual = harmonic.basic(
                d["observation"][mask, j], d["model_" + branch][mask, j]
            )
            if "harmonics" in expected:
                actual["harmonics"] = harmonic.decompose(
                    d["t"][mask] - d["t"][0],
                    d["observation"][mask, j],
                    d["model_" + branch][mask, j],
                    plan["period_hours"],
                )
            equal(expected, actual)
    comparison = json.loads(
        (r / "methods/tools/validation/coastal_currents/plan.json").read_text()
    )
    d, _ = native.load_pairs(r / "radar-500m")
    old500 = json.loads((r / "radar-500m/results.json").read_text())
    for name, loc in [
        ("bay_owned_all", np.ones(len(d["lon"]), bool)),
        ("bay_inside_Gate", d["gate_inside"]),
        ("bay_outside_Gate", ~d["gate_inside"]),
    ]:
        equal(
            old500["panels"][name],
            controls.panels({**d, "mask": d["mask"] & loc[None, :]}, comparison),
        )
    native_results = json.loads((r / "native-compare-r2/results.json").read_text())
    boxes = {
        "all_Bay": [-90, 90, -180, 180],
        "near_Gate": [37.72, 37.90, -122.65, -122.40],
        "near_Gate_inside": [37.72, 37.90, -122.65, -122.40],
        "near_Gate_outside": [37.72, 37.90, -122.65, -122.40],
        "Pacifica_HalfMoon": [37.30, 37.72, -122.80, -122.35],
        "north_coast": [37.90, 38.30, -123.40, -122.40],
    }
    blocks = {
        "all": (0, 336),
        "B1": (0, 72),
        "B2": (72, 144),
        "B3": (144, 216),
        "B4": (216, 288),
        "B5": (288, 336),
    }
    for cohort, record in native_results["cohorts"].items():
        path = r / "native-compare-r2" / record["paired_file"]
        assert native.sha(path) == record["paired_sha256"]
        with np.load(path) as z:
            d = {k: z[k] for k in z.files}
        valid = d["native_face"] >= 0
        for i in range(len(d["t"])):
            uv = d["native_layers"][i][:, valid]
            depth = d["native_depth_m"][i, valid]
            sigma = d["native_sigma"][i]
            views = {
                "native2m": native.surface(uv, depth, sigma, 2),
                "native1m": native.surface(uv, depth, sigma, 1),
                "nativeTop": uv[0],
                "nativeMean": uv.mean(axis=0),
            }
            for key, value in views.items():
                err = float(abs(value - d["model_" + key][i, valid]).max())
                assert err < 1e-12
                count += len(value)
                maxerror = max(maxerror, err)
        hours = (d["t"] - 1795219200) / 3600
        for panel, (south, north, west, east) in boxes.items():
            loc = (
                (d["lat"] >= south)
                & (d["lat"] <= north)
                & (d["lon"] >= west)
                & (d["lon"] <= east)
            )
            if panel == "near_Gate_inside":
                loc &= d["gate_inside"]
            if panel == "near_Gate_outside":
                loc &= ~d["gate_inside"]
            for block, (lo, hi) in blocks.items():
                expected = record["panels"][panel][block]
                base = loc[None, :] & ((hours >= lo) & (hours < hi))[:, None]
                mask = d["mask"] & base
                initial = d["original_mask"] & base
                for k, v in {
                    "original_pairs": int(initial.sum()),
                    "common_pairs": int(mask.sum()),
                    "distinct_hours": int(mask.any(axis=1).sum()),
                    "observed_cells": int(mask.any(axis=0).sum()),
                    "native_absent_pairs": int((initial & ~valid[None, :]).sum()),
                    "native_dry_pairs": int(
                        (initial & valid[None, :] & ~d["native_wet"]).sum()
                    ),
                }.items():
                    equal(expected[k], v)
                for key, value in expected["metrics"].items():
                    equal(
                        value,
                        native.score(d["observation"][mask], d["model_" + key][mask]),
                    )
                if mask.any():
                    equal(
                        expected["operator_difference_rms_mps"],
                        {
                            key: float(np.sqrt(np.mean(abs((d[x] - d[y])[mask]) ** 2)))
                            for key, x, y in [
                                ("remap", "model_raw_surface2m", "model_native2m"),
                                ("1m_minus_2m", "model_native1m", "model_native2m"),
                                ("top_minus_2m", "model_nativeTop", "model_native2m"),
                            ]
                        },
                    )
                    equal(
                        expected["first_layer_thickness_m_percentiles_0_50_95_100"],
                        np.percentile(
                            d["native_top_thickness_m"][mask], [0, 50, 95, 100]
                        ).tolist(),
                    )
                repeat = mask & np.isfinite(d["repeat24h"])
                equal(expected["repeat_common_pairs"], int(repeat.sum()))
                for key, value in expected["repeat_common_metrics"].items():
                    equal(
                        value,
                        native.score(
                            d["observation"][repeat],
                            (
                                d["repeat24h"]
                                if key == "repeat24h"
                                else d["model_" + key]
                            )[repeat],
                        ),
                    )
    support = json.loads((r / "speed-support-r1/results.json").read_text())
    for cohort, record in support["cohorts"].items():
        d, _ = native.load_pairs(r / ("legacy" if cohort == "2km" else "radar-500m"))
        with np.load(r / "speed-support-r1" / (cohort + "-support.npz")) as z:
            wet, fast, obs = z["wet"], z["fast"], z["observed"]
        assert (
            np.array_equal(fast, abs(d["model_raw_surface2m"]) > 1)
            and np.array_equal(obs, d["mask"])
            and not (obs & ~wet).any()
        )
        for j, row in enumerate(record["cells"]):
            equal(row["paired_observations"], int(obs[:, j].sum()))
            for key, choose in [
                ("model_at_most1mps", ~fast[:, j]),
                ("model_above1mps", fast[:, j]),
            ]:
                pick = wet[:, j] & choose
                equal(
                    row["bins"][key],
                    {
                        "wet_model_pairs": int(pick.sum()),
                        "observed_pairs": int((pick & obs[:, j]).sum()),
                    },
                )
    result = {
        "success": True,
        "arithmetic_checks": count,
        "max_abs_difference": maxerror,
        "source_sha256": native.sha(__file__),
        "limits": "Reproduces descriptive harmonic cell fits, every500m score panel, native vertical views and allnative panel arithmetic, and speed support cell counts. Does not re-download source, rerun full coarse extraction, validate projection or assert radar truth. Independent500m source/vector audit is separately retained.",
    }
    a.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
